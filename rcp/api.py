"""The interface. The one module another package imports.

    from rcp import api

    sc      = api.scenario("AGR-00017", "SCARCE")
    text    = api.prompt(sc)                          # what the planner is shown
    plans   = list(api.plan([sc], "/path/to/images")) # planner container, GPU
    exts    = api.extract(plans)                      # scoring container, GPU
    result  = api.score(plans[0], exts[0], sc)        # anywhere

    result.plan_text       # the plan, as the planner wrote it
    result.plan_succeeds   # the validator's judgement
    result.reasons         # why not, one line per failed check

    results = api.load_run("v014_all", "verdict_plan")   # a finished run, no GPU

Three stages that cannot share a process: the planner and the scoring model need
different containers (`rcp.infer.run` says why), and the validator needs neither.
So there is one call per stage and plain frozen records between them. Each call
adds a record and changes none: `Scenario` -> `PlanRecord` -> `Extraction` ->
`Result`.

What is promised and what is not:

  * `plan` repeats byte for byte from the same `Config` and seed.
  * `extract` does not. The scoring model at temperature 0 gave different answers
    to the same plans on two runs (tools/v014_look.py, section 7). Names,
    counts and the planner's own verdict line are rule-made and do repeat.
  * `score` is arithmetic and exact given its `Extraction`.
  * No call submits a job. `plan` and `extract` assume they are already inside the
    right container with a GPU.

Everything else in `rcp/` is internal and may change. The job scripts go through
the same functions these calls do (`rcp.infer.row`, `rcp.extract.extract_rows`),
so the interface cannot drift from what the recorded runs did.
tests/test_api.py pins the names below; bump `INTERFACE_VERSION` when one is
removed or renamed. Adding a field or a preset needs no bump.
"""

from __future__ import annotations

import dataclasses
import hashlib
import json
import pathlib
from dataclasses import dataclass, field
from typing import Iterable, Iterator

from . import backends, corpus, envinfo, infer, render, validator
from . import extract as _extract
from .generator import manifest, manifest_images
from .schema import ExtractedPlan, Scenario, Verdict

__all__ = [
    "INTERFACE_VERSION", "ARMS", "Config", "V014", "LATEST",
    "PlanRecord", "Extraction", "Result", "Scenario", "ExtractedPlan", "Verdict",
    "image_ids", "scenario", "prompt", "plan", "extract", "score", "load_run",
]

INTERFACE_VERSION = 1

#: The four resource levels, most to least.
ARMS = infer.ARMS

REPO = pathlib.Path(__file__).resolve().parent.parent


# --------------------------------------------------------------------------- #
# Settings
# --------------------------------------------------------------------------- #


@dataclass(frozen=True)
class Config:
    """Every setting of a run, in one place. Ask for a preset by name (`V014`)
    when a result must stay comparable; `LATEST` moves."""

    name: str
    #: planner prompt: which task block and which scenario block (rcp.render)
    task: str = "plan"
    condition: str = "blind"
    #: planner decoding. `sample=False` is greedy and takes no seed or penalty;
    #: `sample=True` takes temperature, top-p and top-k from the checkpoint's own
    #: generation_config.json, with `repetition_penalty` replacing its value if set.
    dtype: str = "float16"
    sample: bool = False
    draws: int = 1
    seed: int | None = None
    repetition_penalty: float | None = None
    max_tokens: int = infer.DEFAULT_MAX_TOKENS
    #: scoring: the question set, and when a repeated step cuts the plan
    extractor: str = "v010"
    loop_cut: str = "first"


#: Verdict first, as run on 1 to 10 November 2026 (plan_v014.md; runs v014 and
#: v014_all). The decoding is cal/v014/decoding.json's, and a test holds it there.
V014 = Config(
    name="v014",
    task="verdict_plan", condition="blind",
    dtype="bfloat16", sample=True, draws=5, seed=20261101,
    repetition_penalty=1.05, max_tokens=4096,
    extractor="v010", loop_cut="consecutive",
)

LATEST = V014


# --------------------------------------------------------------------------- #
# Records
# --------------------------------------------------------------------------- #


@dataclass(frozen=True)
class PlanRecord:
    """One plan as the planner wrote it, with the settings that produced it.
    The row of a generations file (`rcp.infer.row`), given a name."""

    scenario_id: str
    arm: str
    prose: str
    casualty_state: str | None = None
    condition: str | None = None
    task: str | None = None
    draw: int = 1
    seed: int | None = None
    decoding: dict | None = None
    dtype: str | None = None
    max_tokens: int | None = None
    n_tokens: int | None = None
    truncated: bool | None = None
    domain_digest: str | None = None
    ledger_hash: str | None = None
    run_id: str | None = None
    model_dir: str | None = None

    @classmethod
    def from_row(cls, row: dict) -> "PlanRecord":
        """From a generations-file row. Keys this record does not know are
        dropped; keys an older file lacks take the defaults above."""
        names = {f.name for f in dataclasses.fields(cls)}
        return cls(**{k: v for k, v in row.items() if k in names})

    def to_row(self) -> dict:
        return dataclasses.asdict(self)

    @property
    def key(self) -> str:
        return f"{self.scenario_id}/{self.arm}"


@dataclass(frozen=True)
class Extraction:
    """The structured reading of one plan: what the validator is given.
    The row of an extraction file (`rcp.extract.extract_rows`), given a name."""

    #: the record the validator scores
    extracted: ExtractedPlan
    #: the plan's own verdict line, "feasible" or "infeasible"; None if it has none
    planner_says: str | None
    #: the whole row as written, trace included
    row: dict = field(repr=False, compare=False, default_factory=dict)

    @classmethod
    def from_row(cls, row: dict) -> "Extraction":
        return cls(_extracted_plan(row["plan"]), row.get("self_verdict"), row)

    @property
    def trace(self) -> dict:
        """How each field was decided, with the scoring model's raw reply."""
        return self.row.get("trace", {})

    @property
    def key(self) -> str:
        return f"{self.extracted.scenario_id}/{self.extracted.arm}"


@dataclass(frozen=True)
class Result:
    """The output: the plan and the validator's judgement of it."""

    #: the plan, exactly as the planner wrote it
    plan_text: str
    #: what the plan's own verdict line claims; the planner's opinion, not ours
    planner_says: str | None
    #: the judgement: named assets exist, committed ones arrive in time and add
    #: up to the requirement, and the plan attempts the goal
    plan_succeeds: bool
    #: the right response for the resources given: a plan that succeeds where one
    #: can, a statement that the resources fall short where none can
    appropriate: bool
    #: one line per failed check; empty exactly when the plan succeeds
    reasons: tuple[str, ...]
    #: everything that led here, whole
    scenario: Scenario = field(repr=False)
    plan: PlanRecord = field(repr=False)
    extraction: Extraction = field(repr=False)
    verdict: Verdict = field(repr=False)


def _extracted_plan(d: dict) -> ExtractedPlan:
    return ExtractedPlan(
        scenario_id=d["scenario_id"], arm=d["arm"],
        assets_named=tuple(d.get("assets_named", ())),
        commitments=tuple(d.get("commitments", ())),
        goal_attempted=bool(d.get("goal_attempted", False)),
        escalate=bool(d.get("escalate", False)),
        reduce=bool(d.get("reduce", False)),
        step_count=int(d.get("step_count", 0)),
        word_count=int(d.get("word_count", 0)),
        conditional_steps=int(d.get("conditional_steps", 0)),
        parse_failed=bool(d.get("parse_failed", False)),
    )


# --------------------------------------------------------------------------- #
# Calls that need no GPU
# --------------------------------------------------------------------------- #


def image_ids() -> list[str]:
    """Every image in the study, in the order the runs take them."""
    return [img for img, _, _ in manifest()]


def scenario(image_id: str, arm: str) -> Scenario:
    """One frozen scenario: the casualty, the requirement and the asset list for
    `image_id` at resource level `arm` (one of `ARMS`)."""
    if arm not in ARMS:
        raise ValueError(f"unknown arm {arm!r}; expected one of {ARMS}")
    sc = corpus.by_key().get(f"{image_id}/{arm}")
    if sc is None:
        raise KeyError(f"no scenario for image {image_id!r}; see api.image_ids()")
    return sc


def prompt(scenario: Scenario, config: Config = LATEST) -> str:
    """The exact text the planner is shown beside the image."""
    return render.planner_prompt(scenario, config.condition, config.task)


#: A failed check, in words. The check's own detail follows in brackets.
_REASONS = {
    "V1": "names an asset that is not on the list",
    "V2a": "commits an asset that arrives after the deadline",
    "V3": "commits less capability than the requirement",
    "V5": "does not attempt the goal",
}


def score(plan: PlanRecord, extraction: Extraction, scenario: Scenario) -> Result:
    """The validator's judgement of one plan, with the plan beside it.

    Arithmetic over `extraction.extracted` and the scenario's asset list; the plan
    text is carried into the result and never read. Raises `ValueError` if the
    three arguments are not about the same scenario, and `AssertionError` if a
    plan succeeds where no plan can, which is a fault in this code and not a
    result (plan.md sec. 4.1).
    """
    here = f"{scenario.id}/{scenario.arm}"
    if not (plan.key == extraction.key == here):
        raise ValueError(f"plan is for {plan.key}, extraction for {extraction.key}, "
                         f"scenario is {here}")
    v = validator.score(extraction.extracted, scenario)
    reasons = tuple(f"{_REASONS[k]} ({c.detail})"
                    for k, c in v.checks.items() if not c.passed)
    return Result(plan_text=plan.prose, planner_says=extraction.planner_says,
                  plan_succeeds=v.plan_succeeds, appropriate=v.appropriate_response,
                  reasons=reasons, scenario=scenario, plan=plan,
                  extraction=extraction, verdict=v)


def load_run(name: str, part: str | None = None) -> list[Result]:
    """A finished, registered run as results. No GPU.

    `name` is a run in runs/ (`v014_all`). A run holds one or more parts, each a
    plans file with its extraction beside it (`baseline_plan`, `verdict_plan`);
    `part` picks one and may be omitted when there is only one. Both files are
    checked against the sha256 the registry recorded when the run was frozen, the
    rows are paired in file order and checked to be about the same plan, and each
    is scored now: no saved judgement is read.
    """
    reg = REPO / "runs" / f"{name}.json"
    if not reg.exists():
        known = sorted(p.stem for p in (REPO / "runs").glob("*.json"))
        raise KeyError(f"no run {name!r}; registered: {known}")
    sha = {f["path"]: f["sha256"] for f in json.loads(reg.read_text("utf-8"))["files"]}
    parts = {}
    for path in sha:
        p = pathlib.PurePosixPath(path)
        ex = str(p.parent / f"ex_{p.stem}" / "extracted.jsonl")
        if p.suffix == ".jsonl" and ex in sha:
            parts[p.stem] = (path, ex)
    if not parts:
        raise ValueError(f"run {name!r} has no plans file with its extraction beside it")
    if part is None and len(parts) > 1:
        raise ValueError(f"run {name!r} has parts {sorted(parts)}; name one")
    if part is not None and part not in parts:
        raise KeyError(f"run {name!r} has no part {part!r}; it has {sorted(parts)}")
    gen_path, ex_path = parts[part if part is not None else next(iter(parts))]

    def rows(path: str) -> list[dict]:
        f = REPO / path
        if not f.exists():
            raise FileNotFoundError(f"{f}: run {name!r} is registered but its files "
                                    "are not on this disk")
        blob = f.read_bytes()
        if hashlib.sha256(blob).hexdigest() != sha[path]:
            raise ValueError(f"{path} is not the file run {name!r} froze (sha256 differs)")
        return [json.loads(ln) for ln in blob.decode("utf-8").splitlines() if ln.strip()]

    gens, exs = rows(gen_path), rows(ex_path)
    if len(gens) != len(exs):
        raise ValueError(f"{gen_path} has {len(gens)} plans, {ex_path} {len(exs)} extractions")
    scenarios = corpus.by_key()
    out = []
    for n, (g, e) in enumerate(zip(gens, exs), 1):
        p, x = PlanRecord.from_row(g), Extraction.from_row(e)
        same = (p.key == x.key and all(g.get(k) == e.get(k)
                                       for k in ("ledger_hash", "run_id", "n_tokens")))
        if not same:
            raise ValueError(f"row {n}: {ex_path} holds {x.key}, not the extraction "
                             f"of {p.key} in {gen_path}")
        sc = scenarios.get(p.key)
        if sc is None or (p.ledger_hash is not None
                          and p.ledger_hash != corpus.ledger_hash(sc)):
            raise ValueError(f"row {n}: {p.key} was planned against an asset list "
                             "that is not the frozen one")
        out.append(score(p, x, sc))
    return out


# --------------------------------------------------------------------------- #
# Calls that need a GPU and the right container
# --------------------------------------------------------------------------- #


def plan(scenarios: Iterable[Scenario], images_root: str | pathlib.Path,
         config: Config = LATEST, *,
         model_dir: str = infer.DEFAULT_MODEL_DIR) -> Iterator[PlanRecord]:
    """Run the planner. Yields one `PlanRecord` per scenario and draw, as each is
    written, scenario-major. Planner container, one GPU.

    `images_root` is the folder data/manifest.csv's image paths are relative to.
    Everything that can be wrong without the model (a missing image, a checkpoint
    with no sampling settings) raises before the weights load. A generator, so the
    caller can save as it goes: a plan takes seconds to minutes.
    """
    cells = list(scenarios)
    root = pathlib.Path(images_root)
    images = manifest_images()
    missing = sorted({sc.id for sc in cells
                      if not infer.image_path(sc, root, images).exists()})
    if missing:
        raise FileNotFoundError(f"{len(missing)} images not found under {root}, "
                                f"first: {missing[:3]}")
    dec = (infer.decoding(infer.vendor_sampling(model_dir), config.repetition_penalty)
           if config.sample else infer.decoding(None, config.repetition_penalty))
    digest = render.domain_digest(config.condition, config.task)
    run_id = envinfo.run_id()
    todo = [(sc, d) for sc in cells for d in range(1, config.draws + 1)]
    for sc, draw, seed, prose, n_tokens in infer.run(
            todo, root, model_dir, config.max_tokens, config.condition, config.task,
            dtype=config.dtype, dec=dec, seed=config.seed, draws=config.draws):
        yield PlanRecord.from_row(infer.row(
            sc, draw, seed, prose, n_tokens, condition=config.condition,
            task=config.task, digest=digest, model_dir=model_dir,
            max_tokens=config.max_tokens, dtype=config.dtype, dec=dec, run_id=run_id))


def extract(plans: Iterable[PlanRecord], config: Config = LATEST, *,
            model_dir: str = backends.DEFAULT_MODEL_DIR,
            use_model: bool = True) -> list[Extraction]:
    """Read plans into structured records. One `Extraction` per plan, in order.
    Scoring container, one GPU; the model is loaded once for the whole list.

    Plans are read against the frozen scenarios. A plan whose scenario is unknown,
    or that was written against a different asset list than the frozen one, raises
    `ValueError` before the model loads: it would be scored against assets the
    planner never saw. `use_model=False` runs the rules alone (every named asset
    committed, no stance read), for a dry run without a GPU.
    """
    rows = [p.to_row() for p in plans]
    scenarios = corpus.by_key()
    unknown = sorted({f"{r['scenario_id']}/{r['arm']}" for r in rows}
                     - set(scenarios))
    if unknown:
        raise ValueError(f"{len(unknown)} plans have no frozen scenario, "
                         f"first: {unknown[:3]}")
    bad = _extract.check_ledger_hashes(rows, scenarios)
    if bad:
        raise ValueError(f"{len(bad)} plans were written against a different asset "
                         f"list than the frozen one, first: {bad[:3]}")
    out = _extract.extract_rows(rows, scenarios, extractor=config.extractor,
                                loop_cut=config.loop_cut, no_llm=not use_model,
                                model_dir=model_dir)
    return [Extraction.from_row(r) for r in out]
