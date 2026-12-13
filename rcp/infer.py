"""The planner. Image + prompt -> prose, one row per (image, arm). plan.md §7.1.

This is the only stage that sees an image and the only stage whose output is not
determined by the repo: everything downstream of `generations.jsonl` is arithmetic
on a frozen corpus. It is therefore also the only stage worth resuming rather than
rerunning, which `--resume` does by scenario key and draw.

**Decoding is greedy, k=1, in float16** (§7.1), and that is the default and the
study's setting. A sampled planner would put variance in the stimulus as well as
the instrument, and §9.4's MDE is derived against one generation per cell.
`--dtype`, `--sample`, `--seed` and `--draws` exist for plan_v014.md's Stage A
decoding check, which reruns cells in bfloat16 (the checkpoint's own dtype), greedy
and sampled with several seeded draws per cell, because greedy loops (D9) reached
a third of `SURPLUS` plans. Every row records its `dtype`, `decoding`, `draw` and
`seed`, and `--resume` refuses a file written under other settings, so rows
generated under different settings can never be pooled unnoticed: the same rule
as `domain_digest` below.

**`--sample` reads its settings from the checkpoint's own `generation_config.json`**
(temperature, top_p, top_k, repetition_penalty) rather than taking them as typed
values. The setting under test is the vendor's, so the code copies it instead of a
person retyping it: verbatim, and verifiable, because that file is one of those
`envinfo`'s weights hash covers. The values are then passed to `generate`
explicitly and written on every row, so what is recorded is what ran, not what the
library resolved from its own defaults. `--repetition-penalty` is the one
override, and it lands in the same recorded dict.

**The prompt is assembled by `rcp.render`, not here.** This module's whole job is
batching, image loading and I/O, so Rule 2's byte-identity property is a property of
one module with one test, not of the inference path. `domain_digest` is written into
every row: two runs with different digests are not comparable and must not be pooled.
Decoding does not touch the prompt, so `--dry-run` writes the same prompts whatever
the decoding flags say.

**Why `llm.generate` with explicit `multi_modal_data` rather than `llm.chat`.** The
chat path builds the multimodal template itself, and which placeholder it inserts has
changed across vLLM versions. Applying the processor's chat template here makes the
exact string the model sees a thing this repo can print and diff — the same reason
the extractor's prompt building lives in a pure function.
"""

from __future__ import annotations

import argparse
import csv
import json
import os
import pathlib
import sys

from . import corpus as frozen
from . import envinfo
from .generator import MANIFEST, manifest, manifest_images
from .render import CONDITIONS, TASKS, domain_digest, planner_prompt
from .schema import Scenario

#: §7.1's planner. Vision-language, 8B, fits one RTX6000Ada. The checkpoint is
#: bfloat16; the study runs it in float16 (see `run`), and `--dtype` selects.
DEFAULT_MODEL_DIR = "/data/$USER/qwen3vl-8b"

#: A salvage plan in numbered steps. Generous enough that a long plan is not
#: truncated into a parse failure, and §9.2 reports word count per arm, so a cap
#: that bit would be a ceiling artifact in the headline's own control column.
#: 1024 did bite: 37 blind and 31 stated exploratory plans stopped mid-sentence
#: (docs/deviations.md). Every row now records its token count and whether it hit
#: the cap, so any truncation that remains is counted rather than inferred.
DEFAULT_MAX_TOKENS = 2048

#: Arms in §7.2's order. Written out rather than derived so the output file's row
#: order is stable across runs.
ARMS = ("SURPLUS", "SUFFICIENT", "SCARCE", "INFEASIBLE")

#: Load dtypes `--dtype` accepts. float16 is the default and the study's (D10's
#: dtype check); bfloat16 is the checkpoint's own.
DTYPES = ("float16", "bfloat16")

#: The settings `--sample` takes from the checkpoint's generation_config.json, and
#: the keys a row's `decoding` carries beside `do_sample`.
SAMPLING_KEYS = ("temperature", "top_p", "top_k", "repetition_penalty")

#: What `--photo` attaches to the prompt. `real` is the study's: every scenario
#: with its own image. `none` attaches nothing, and `swap` attaches the image of
#: another scenario, of a different casualty state (`SWAP_FILE`). The text is the
#: same under all three, so the prompt digest is too; the row's `photo` is what
#: tells them apart, and `--resume` refuses a file written under another.
PHOTOS = ("real", "none", "swap")

#: `--photo swap`'s pairing, `id,state,shown_id,shown_state` per image. Written
#: once by tools/photo.py and committed before any swapped run.
SWAP_FILE = MANIFEST.parent / "photo_swap.csv"


def key(sc: Scenario) -> str:
    return f"{sc.id}/{sc.arm}"


def draw_key(cell: str, draw: int) -> str:
    """`key(sc)` plus a draw, `scenario_id/arm#draw`: what `--resume` counts.

    The cell key stays the join key downstream. This is the key of one
    generation, and under `--draws` a cell has several.
    """
    return f"{cell}#{draw}"


def draw_seed(seed: int | None, draw: int) -> int | None:
    """The seed draw `draw` (1-based) is generated under: `seed + draw - 1`.

    Set per draw rather than once per job, so a draw's sample depends on its own
    row's seed and not on which cells ran before it in the job: a resumed job, or
    one narrowed by `--ids-file`, draws what an uninterrupted run would have on the
    same card and software. Draw d of every cell therefore starts from the same
    seed. Their images and ledgers differ, so that couples the cells' random
    streams without repeating a sample; within a cell the draws are independent.
    Greedy has no seed, and `None` stays `None`.
    """
    return None if seed is None else seed + draw - 1


def vendor_sampling(model_dir: str) -> dict:
    """The checkpoint's own sampling settings: `<model_dir>/generation_config.json`.

    A missing setting is an error, not a default: a value this repo filled in
    would no longer be the vendor's setting, which is the thing `--sample` exists
    to run.
    """
    path = pathlib.Path(os.path.expandvars(model_dir)) / "generation_config.json"
    cfg = json.loads(path.read_text(encoding="utf-8"))
    missing = [k for k in SAMPLING_KEYS if cfg.get(k) is None]
    if missing:
        raise ValueError(f"{path} sets no {', '.join(missing)}; --sample uses the "
                         "checkpoint's setting verbatim and will not fill a gap")
    return {"temperature": float(cfg["temperature"]), "top_p": float(cfg["top_p"]),
            "top_k": int(cfg["top_k"]),
            "repetition_penalty": float(cfg["repetition_penalty"])}


def decoding(sampling: dict | None = None,
             repetition_penalty: float | None = None) -> dict:
    """The `decoding` dict a row records: `do_sample` and the four settings.

    `sampling=None` is greedy, and its four settings are null rather than the
    checkpoint's: none of them takes effect under greedy decoding, and a row that
    named them would read as if they had. Otherwise the four come from `sampling`
    (`vendor_sampling`), and `repetition_penalty`, if given, replaces that one.
    """
    if sampling is None:
        if repetition_penalty is not None:
            raise ValueError("a repetition penalty overrides the vendor's sampling "
                             "setting; greedy stays the study's do_sample=False alone")
        return {"do_sample": False, **dict.fromkeys(SAMPLING_KEYS)}
    dec = {"do_sample": True, **{k: sampling[k] for k in SAMPLING_KEYS}}
    if repetition_penalty is not None:
        dec["repetition_penalty"] = float(repetition_penalty)
    return dec


def generate_kwargs(dec: dict) -> dict:
    """What `model.generate` is given, beyond the inputs and the token cap.

    Greedy is `do_sample=False` and nothing else, exactly as the study ran:
    do_sample=False is the decisive flag, and a temperature passed alongside it
    only earns a warning and cannot take effect. Sampled passes all four settings
    explicitly, so the values used are the values recorded rather than whatever
    the library merges from its own defaults and the checkpoint's.
    """
    if not dec["do_sample"]:
        return {"do_sample": False}
    return {"do_sample": True, **{k: dec[k] for k in SAMPLING_KEYS}}


def image_path(sc: Scenario, root: pathlib.Path, images: dict[str, str]) -> pathlib.Path:
    rel = images.get(sc.id)
    if rel is None:
        raise KeyError(f"{sc.id} is not in data/manifest.csv — rerun tools/build_manifest.py")
    return root / rel


def swap_pairs(path: pathlib.Path = SWAP_FILE) -> dict[str, str]:
    """`{scenario id: id of the image shown in its place}`, for `--photo swap`."""
    with path.open(encoding="utf-8", newline="") as fh:
        return {r["id"]: r["shown_id"] for r in csv.DictReader(fh)}


def shown(ids: set[str], photo: str) -> dict[str, str | None]:
    """The id of the image each scenario is shown under `photo`; None is no image."""
    if photo == "real":
        return {i: i for i in ids}
    if photo == "none":
        return dict.fromkeys(ids)
    if photo == "swap":
        pairs = swap_pairs()
        unpaired = sorted(ids - set(pairs))
        if unpaired:
            raise ValueError(f"{len(unpaired)} images have no partner in {SWAP_FILE}, "
                             f"first: {unpaired[:3]}")
        return {i: pairs[i] for i in ids}
    raise ValueError(f"unknown photo {photo!r}; expected one of {PHOTOS}")


def corpus(limit: int | None = None, arms: tuple[str, ...] = ARMS,
           path: pathlib.Path = frozen.CORPUS_FILE) -> list[Scenario]:
    """The corpus, ordered image-major then by §7.2's arm order.

    Image-major matters for a partial run: `--limit 40` is then 10 complete images
    across all four arms rather than 40 cells of one arm, so an interrupted run still
    supports the paired trend test (§9.2) on a complete-case subset.

    `arms` narrows to a single arm for the disclosure experiment, which is run at
    `SUFFICIENT` only. `--limit` divides by the number of arms actually requested,
    so the "keeps arms complete" property holds for one arm as well as four.

    `path` is the frozen study corpus or another frozen one over the same images
    (data/corpus_mixed.jsonl), checked against the sha256 beside it.
    """
    bad = [a for a in arms if a not in ARMS]
    if bad:
        raise ValueError(f"unknown arm(s) {bad}; expected from {ARMS}")
    rows = manifest()
    if limit:
        rows = rows[:max(1, limit // len(arms))]
    # The frozen corpus, not a regeneration (rcp.corpus): the ledger the planner
    # sees must be byte-for-byte the one extraction scores against.
    by_key = frozen.by_key(path)
    out = []
    for img, _, _ in rows:
        for arm in arms:
            sc = by_key.get(f"{img}/{arm}")
            if sc is not None:
                out.append(sc)
    return out


def done_keys(path: pathlib.Path, digest: str | None = None, *,
              dtype: str | None = None, dec: dict | None = None,
              seed: int | None = None, photo: str | None = None,
              ledgers: dict[str, str] | None = None) -> set[str]:
    """Draw keys already present in an output file, for `--resume`.

    A key is `scenario_id/arm#draw` (`draw_key`). A row with no `draw` field is
    draw 1, which every row written before `--draws` existed was, so those files
    resume unchanged.

    The key is not the condition, the dtype or the decoding, so resuming into a
    file written under another of them would skip every cell and report success.
    Given `digest`, a row carrying a different `domain_digest` is therefore an
    error, not a skip. Given `dtype` or `dec`, so is a row generated in another
    dtype or under another decoding dict: pooling greedy and sampled rows in one
    file would be silent contamination. A row without those fields predates them,
    and every such row was float16 greedy, so it is read as that rather than
    waved through. Given `seed`, so is a row whose seed is not `draw_seed(seed,
    draw)`: a resumed sampled run under another `--seed` could reuse a seed the
    file already holds and pool one sample as two draws. Given `photo`, so is a
    row written under another `--photo`: the digest cannot tell those apart,
    because the text is the same. A row without the field predates it and was
    shown its own image. Given `ledgers` (`{cell: ledger_hash}` of this run's
    corpus), so is a row written against another ledger for its cell: resuming
    under another `--corpus` would pool plans for two ledgers under one key.
    """
    if not path.exists():
        return set()
    legacy = decoding()
    seen = set()
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        try:
            r = json.loads(line)
        except json.JSONDecodeError:
            continue
        if digest is not None and r.get("domain_digest") not in (None, digest):
            raise ValueError(
                f"{path} holds rows from another prompt/condition (domain_digest "
                f"{str(r.get('domain_digest'))[:12]}…); write this run to its own file")
        if dtype is not None and r.get("dtype", "float16") != dtype:
            raise ValueError(
                f"{path} holds rows generated in another dtype ({r.get('dtype', 'float16')}"
                f", not {dtype}); write this run to its own file")
        if dec is not None and r.get("decoding", legacy) != dec:
            raise ValueError(
                f"{path} holds rows from another decoding ({r.get('decoding', legacy)}, "
                f"not {dec}); write this run to its own file")
        if photo is not None and r.get("photo", "real") != photo:
            raise ValueError(
                f"{path} holds rows written under --photo {r.get('photo', 'real')}, "
                f"not {photo}; write this run to its own file")
        cell = f"{r.get('scenario_id')}/{r.get('arm')}"
        if ledgers is not None and r.get("ledger_hash") not in (None, ledgers.get(cell)):
            raise ValueError(
                f"{path} holds a plan for {cell} written against another ledger; "
                "resume a run with its own --corpus")
        draw = int(r.get("draw", 1))
        if seed is not None and r.get("seed") != draw_seed(seed, draw):
            raise ValueError(
                f"{path} holds draw {draw} of {r.get('scenario_id')}/{r.get('arm')} "
                f"under seed {r.get('seed')}, not {draw_seed(seed, draw)} (--seed {seed}); "
                "resume a sampled run with its own --seed")
        if r.get("prose", "").strip():
            seen.add(draw_key(f"{r['scenario_id']}/{r['arm']}", draw))
    return seen


def run(todo: list[tuple[Scenario, int]], root: pathlib.Path, model_dir: str,
        max_tokens: int = DEFAULT_MAX_TOKENS, condition: str = "blind",
        task: str = "plan", *, dtype: str = "float16", dec: dict | None = None,
        seed: int | None = None, draws: int = 1,
        photos: dict[str, str | None] | None = None):
    """Yield `(scenario, draw, seed, prose, n_tokens)` per generation. Cluster-only.

    `todo` is `(scenario, draw)` pairs; `dec` is a `decoding` dict, greedy if
    omitted; `seed` is `--seed`, and each sampled draw runs under
    `draw_seed(seed, draw)`, set immediately before its `generate` so nothing
    between draws can consume the stream. `draws` only labels the progress line.
    `photos` is `shown`'s map, the image each scenario is shown; omitted, every
    scenario is shown its own.

    **Transformers, not vLLM.** The planner runs in `castor_qwen.sif`, which is the
    container QWEN-Maritime already validated against these exact weights on this
    cluster, and it carries no vLLM -- `castor_judge.sif` has vLLM but its 0.8.5
    registry has no `qwen3_vl`, so neither container can do both. The call shape
    below is copied from `QWEN-Maritime/CASTOR/run_inference.py` rather than
    invented, including the `dtype=` keyword, because that is the version-matched
    spelling on the installed transformers there. Its float16 came with it and is
    the default, so the study reproduces; the checkpoint's own dtype is bfloat16
    (D10's dtype check), so `dtype` selects.

    **This is a generator so the caller can write as it goes.** vLLM returned the
    whole batch at once and losing it to a walltime kill cost nothing, because a
    rerun was minutes. HF `generate` is one forward pass per cell over ~1-1.5 h, so
    buffering would mean a timeout at 99 % wrote nothing and `--resume` had nothing
    to resume from.
    """
    import torch
    from transformers import AutoProcessor, Qwen3VLForConditionalGeneration

    try:
        from qwen_vl_utils import process_vision_info
    except ImportError:  # pragma: no cover - container-only dependency
        process_vision_info = None

    if dtype not in DTYPES:
        raise ValueError(f"unknown dtype {dtype!r}; expected one of {DTYPES}")
    dec = dec if dec is not None else decoding()
    gen = generate_kwargs(dec)

    resolved = os.path.expandvars(model_dir)
    print(f"  [transformers] loading {resolved} in {dtype}", flush=True)
    processor = AutoProcessor.from_pretrained(resolved)
    model = Qwen3VLForConditionalGeneration.from_pretrained(
        resolved, dtype=getattr(torch, dtype), device_map="cuda")
    model.eval()

    images = manifest_images()
    for i, (sc, draw) in enumerate(todo, 1):
        messages = chat(planner_prompt(sc, condition, task),
                        photo_path(sc.id if photos is None else photos[sc.id], root, images))
        # apply_chat_template inserts the model's own image placeholder tokens;
        # hand-writing them is the thing that silently breaks across versions.
        text = processor.apply_chat_template(
            messages, tokenize=False, add_generation_prompt=True)
        paths = [c["image"] for c in messages[0]["content"] if c["type"] == "image"]
        if not paths:
            img_in = None       # no image: the processor tokenizes the text alone
        elif process_vision_info is not None:
            img_in, _ = process_vision_info(messages)
        else:
            from PIL import Image
            img_in = [Image.open(p).convert("RGB") for p in paths]
        inputs = processor(text=[text], images=img_in,
                           return_tensors="pt", padding=True).to(model.device)

        # Greedy is do_sample=False alone (sec. 7.1); sampled is the four recorded
        # settings, under this draw's seed. `generate_kwargs` says why.
        s = draw_seed(seed, draw) if dec["do_sample"] else None
        if s is not None:
            torch.manual_seed(s)
            torch.cuda.manual_seed_all(s)
        with torch.inference_mode():
            ids = model.generate(**inputs, max_new_tokens=max_tokens, **gen)
        trimmed = ids[0][inputs["input_ids"].shape[1]:]
        prose = processor.decode(trimmed, skip_special_tokens=True)
        label = key(sc) if draws == 1 else f"{draw_key(key(sc), draw)} (seed {s})"
        print(f"  [{i}/{len(todo)}] {label}  {len(prose.split())} words, "
              f"{len(trimmed)} tokens", flush=True)
        yield sc, draw, s, prose, int(len(trimmed))


def photo_path(image_id: str | None, root: pathlib.Path,
               images: dict[str, str]) -> pathlib.Path | None:
    """Where the image `image_id` is, by data/manifest.csv; None for no image."""
    return None if image_id is None else root / images[image_id]


def chat(prompt: str, photo: pathlib.Path | None) -> list[dict]:
    """The one user message the planner reads: the image, if any, then the text."""
    image = [] if photo is None else [{"type": "image", "image": str(photo)}]
    return [{"role": "user", "content": [*image, {"type": "text", "text": prompt}]}]


def row(sc: Scenario, draw: int, seed: int | None, prose: str, n_tokens: int, *,
        condition: str, task: str, digest: str, model_dir: str, max_tokens: int,
        dtype: str, dec: dict, run_id: str, photo: str = "real",
        photo_id: str | None = None) -> dict:
    """One generation as the output file records it. `main` writes this and
    `rcp.api.plan` returns it, so the job and the interface cannot differ.
    `photo_id` is the image shown; under `real` it is the scenario's own."""
    return {
        "scenario_id": sc.id,
        "arm": sc.arm,
        "casualty_state": sc.casualty_state,
        "condition": condition,
        "task": task,
        "prose": prose.strip(),
        "domain_digest": digest,
        "ledger_hash": frozen.ledger_hash(sc),
        "model_dir": model_dir,
        "n_tokens": n_tokens,
        "max_tokens": max_tokens,
        "truncated": n_tokens >= max_tokens,
        "dtype": dtype,
        "decoding": dec,
        "draw": draw,
        "seed": seed,
        "photo": photo,
        "photo_id": sc.id if photo == "real" else photo_id,
        "run_id": run_id,
    }


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    """The CLI, with the decoding flags checked against each other.

    The checks run before any input is read, so a bad combination costs an error
    message rather than a GPU allocation.
    """
    ap = argparse.ArgumentParser(
        description="RCP planner: image + ledger -> salvage plan prose (plan.md §7.1)")
    ap.add_argument("--images", required=True,
                    help="sorted_images root, i.e. the directory holding "
                         "aground/ capsized/ on_fire/ sunken/")
    ap.add_argument("--out", required=True, help="output JSONL")
    ap.add_argument("--model-dir", default=DEFAULT_MODEL_DIR)
    ap.add_argument("--max-tokens", type=int, default=DEFAULT_MAX_TOKENS)
    ap.add_argument("--arm", action="append", choices=list(ARMS), default=None,
                    help="restrict to one arm; repeatable. Default: all four")
    ap.add_argument("--condition", choices=list(CONDITIONS), default="blind",
                    help="casualty-state disclosure. 'blind' (default) is the "
                         "pre-existing prompt; 'stated' adds one line naming the "
                         "state. Recorded in domain_digest so the two cannot pool")
    ap.add_argument("--task", choices=list(TASKS), default="plan",
                    help="'plan' (default) is the study's task block; 'probe_can' and "
                         "'probe_short' are plan_v013.md's YES/NO probe; 'verdict_plan' is "
                         "plan_v014.md's verdict-first task; 'probe_casualty' asks which "
                         "casualty state the vessel is in. Recorded in "
                         "domain_digest so plans and probes cannot pool")
    ap.add_argument("--photo", choices=list(PHOTOS), default="real",
                    help="what is attached: 'real' (default) is each scenario's own "
                         "image; 'none' attaches nothing; 'swap' attaches another "
                         "scenario's image, by data/photo_swap.csv. The text does not "
                         "change. Recorded per row; --resume refuses a file under another")
    ap.add_argument("--corpus", default=str(frozen.CORPUS_FILE),
                    help="frozen corpus JSONL the ledgers are read from, its .sha256 "
                         "beside it (default data/corpus.jsonl; data/corpus_mixed.jsonl "
                         "adds assets rated for the other casualty types). Recorded in "
                         "the environment record; --resume refuses a file under another")
    ap.add_argument("--limit", type=int, default=None,
                    help="first N cells, image-major (keeps arms complete)")
    ap.add_argument("--ids-file", default=None,
                    help="only these image ids, one per line (the v0.11 guard test, "
                         "cal/v011_guard/ids.txt); default: every image")
    ap.add_argument("--resume", action="store_true",
                    help="append, skipping draw keys already in --out")
    ap.add_argument("--dtype", choices=list(DTYPES), default="float16",
                    help="load dtype. float16 (default) is what the study ran, copied "
                         "from QWEN-Maritime; the checkpoint is bfloat16 (D10). "
                         "Recorded per row; --resume refuses a file in another dtype")
    ap.add_argument("--sample", action="store_true",
                    help="sample with the checkpoint's own generation_config.json "
                         "(temperature, top_p, top_k, repetition_penalty) instead of "
                         "greedy; needs --seed. plan_v014.md's decoding check only")
    ap.add_argument("--repetition-penalty", type=float, default=None,
                    help="with --sample: replaces generation_config.json's "
                         "repetition_penalty, and is recorded as the value used")
    ap.add_argument("--seed", type=int, default=None,
                    help="with --sample, required: draw d is generated under "
                         "seed + d - 1, recorded per row")
    ap.add_argument("--draws", type=int, default=1,
                    help="generations per cell (default 1); more than one needs --sample")
    ap.add_argument("--dry-run", action="store_true",
                    help="write the prompts and exit; no model, no GPU")
    args = ap.parse_args(argv)

    if args.sample and args.seed is None:
        ap.error("--sample needs --seed: an unseeded draw cannot be reproduced, "
                 "and its row could not say what it ran under")
    if args.seed is not None and not args.sample:
        ap.error("--seed needs --sample: greedy decoding draws no random numbers, "
                 "so the seed would be recorded and never used")
    if args.repetition_penalty is not None and not args.sample:
        ap.error("--repetition-penalty needs --sample: it overrides the vendor's "
                 "sampling setting, and greedy stays the study's do_sample=False alone")
    if args.repetition_penalty is not None and args.repetition_penalty <= 0:
        ap.error("--repetition-penalty must be positive")
    if args.draws < 1:
        ap.error("--draws must be at least 1")
    if args.draws > 1 and not args.sample:
        ap.error("--draws > 1 needs --sample: greedy decoding is deterministic (D9), "
                 "so a second draw would repeat the first and count one plan twice")
    return args


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    arms = tuple(args.arm) if args.arm else ARMS

    root = pathlib.Path(args.images)
    out = pathlib.Path(args.out)
    if out.exists() and not args.resume and not args.dry_run:
        print(f"ERROR: {out} exists. Pass --resume to continue it (same prompt only), "
              "or write to a new --out.", file=sys.stderr)
        return 1
    out.parent.mkdir(parents=True, exist_ok=True)

    corpus_file = pathlib.Path(args.corpus)
    cells = corpus(args.limit, arms, corpus_file)
    if args.ids_file:
        keep = {ln.strip() for ln in pathlib.Path(args.ids_file).read_text(
            encoding="utf-8").splitlines() if ln.strip() and not ln.startswith("#")}
        unknown = keep - {sc.id for sc in cells}
        if unknown:
            print(f"ERROR: {len(unknown)} ids in {args.ids_file} are not in the corpus, "
                  f"first: {sorted(unknown)[:3]}", file=sys.stderr)
            return 1
        cells = [sc for sc in cells if sc.id in keep]
    images = manifest_images()
    try:
        photos = shown({sc.id for sc in cells}, args.photo)
    except (OSError, ValueError) as e:
        print(f"ERROR: --photo {args.photo}: {e}", file=sys.stderr)
        return 1
    missing = [sc.id for sc in cells if photos[sc.id] is not None
               and not photo_path(photos[sc.id], root, images).exists()]
    if missing:
        print(f"ERROR: {len(set(missing))} images not found under {root}, "
              f"first: {sorted(set(missing))[:3]}", file=sys.stderr)
        return 1

    # Read in a dry run too: a missing or incomplete generation_config.json is
    # then found before a GPU is allocated, not after the weights load.
    if args.sample:
        try:
            dec = decoding(vendor_sampling(args.model_dir), args.repetition_penalty)
        except (OSError, ValueError) as e:
            print(f"ERROR: --sample reads the checkpoint's generation_config.json: {e}",
                  file=sys.stderr)
            return 1
    else:
        dec = decoding()

    digest = domain_digest(args.condition, args.task)
    # Cell-major, so a cell's draws are adjacent and an interrupted run leaves
    # complete cells, as `corpus` leaves complete images.
    todo = [(sc, d) for sc in cells for d in range(1, args.draws + 1)]
    if args.resume:
        already = done_keys(out, digest, dtype=args.dtype, dec=dec, seed=args.seed,
                            photo=args.photo,
                            ledgers={key(sc): frozen.ledger_hash(sc) for sc in cells})
        todo = [(sc, d) for sc, d in todo if draw_key(key(sc), d) not in already]
        pending = {key(sc) for sc, _ in todo}
        cells = [sc for sc in cells if key(sc) in pending]
        print(f"  resuming: {len(already)} done, {len(todo)} to go")
    print(f"  arms         : {', '.join(arms)}")
    print(f"  condition    : {args.condition}")
    print(f"  task         : {args.task}")
    print(f"  photo        : {args.photo}")
    print(f"  corpus       : {corpus_file.name}")
    print(f"  dtype        : {args.dtype}")
    if dec["do_sample"]:
        print("  decoding     : sample, "
              + ", ".join(f"{k}={dec[k]}" for k in SAMPLING_KEYS)
              + f"  (from {args.model_dir}/generation_config.json"
              + (", repetition_penalty overridden" if args.repetition_penalty is not None
                 else "") + ")")
        print(f"  draws        : {args.draws}  (seeds {draw_seed(args.seed, 1)}"
              f"..{draw_seed(args.seed, args.draws)})")
    else:
        print("  decoding     : greedy (do_sample=False)")
        print(f"  draws        : {args.draws}")
    print(f"  cells        : {len(cells)}")
    if args.draws > 1:
        print(f"  generations  : {len(todo)}")
    print(f"  domain digest: {digest}   (Rule 2 - must match across pooled runs)")

    if args.dry_run:
        dest = out.with_suffix(".prompts.jsonl")
        with dest.open("w", encoding="utf-8", newline="\n") as fh:
            for sc in cells:
                fh.write(json.dumps({
                    "scenario_id": sc.id, "arm": sc.arm,
                    "condition": args.condition,
                    "task": args.task,
                    "photo": args.photo,
                    "image": (None if photos[sc.id] is None
                              else str(photo_path(photos[sc.id], root, images))),
                    "prompt": planner_prompt(sc, args.condition, args.task),
                }, sort_keys=True) + "\n")
        print(f"  dry run -> {dest}")
        return 0

    if not todo:
        print("  nothing to do")
        return 0

    # Flushed per generation. A walltime kill then leaves a file `--resume` can read, and
    # a half-written final line is tolerated by `done_keys`, which skips rows it
    # cannot parse rather than aborting.
    # One environment record per job, appended so a resumed file keeps every
    # job's record; each row names the job that wrote it.
    env = envinfo.record(args.model_dir, stage="plan", condition=args.condition,
                         task=args.task, photo=args.photo,
                         arms=list(arms), max_tokens=args.max_tokens,
                         dtype=args.dtype, decoding=dec, draws=args.draws,
                         seed=args.seed,
                         domain_digest=digest, corpus=corpus_file.name,
                         corpus_sha256=frozen.recorded_sha(frozen.sha_file(corpus_file)))
    envinfo.append(out.with_suffix(".env.jsonl"), env)
    print(f"  environment  : {out.with_suffix('.env.jsonl')}  ({env['run_id']})")

    mode = "a" if args.resume and out.exists() else "w"
    n = empty = truncated = 0
    with out.open(mode, encoding="utf-8", newline="\n") as fh:
        for sc, draw, s, prose, n_tokens in run(
                todo, root, args.model_dir, args.max_tokens, args.condition, args.task,
                dtype=args.dtype, dec=dec, seed=args.seed, draws=args.draws,
                photos=photos):
            hit_cap = n_tokens >= args.max_tokens
            fh.write(json.dumps(row(
                sc, draw, s, prose, n_tokens, condition=args.condition,
                task=args.task, digest=digest, model_dir=args.model_dir,
                max_tokens=args.max_tokens, dtype=args.dtype, dec=dec,
                run_id=env["run_id"], photo=args.photo,
                photo_id=photos[sc.id]), sort_keys=True) + "\n")
            fh.flush()
            n += 1
            empty += 0 if prose.strip() else 1
            truncated += hit_cap

    print(f"  {n} generations -> {out}")
    print(f"  empty          : {empty}")
    print(f"  hit max_tokens : {truncated}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
