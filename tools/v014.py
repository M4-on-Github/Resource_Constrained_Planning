"""plan_v014.md: the decoding check (Stage A), then verdict first (Stage B).

    python3 tools/v014.py prepare        # cal/v014/: dev and test ids, Track E split (once)
    python3 tools/v014.py power          # Stage B's power figures (printed, not written)
    python3 tools/v014.py decode-report  # Stage A: results/v014_decode/decode_report.txt and
                                         #   cal/v014/decoding.json (each written once)
    python3 tools/v014.py decode-check   # rebuild both, compare byte for byte
    python3 tools/v014.py cut-check      # sec. 5.2: Stage A's rows under D9's cut and Stage B's,
                                         #   results/v014_cut/cut_check.txt (written once, then compared)
    python3 tools/v014.py flags [JSON]   # rcp.infer's flags for cal/v014/decoding.json
    python3 tools/v014.py sheet          # cal/v014/: ESCALATE sheet, draw 1 of both (once)
    python3 tools/v014.py report         # Stage B: results/v014/report.txt (written once)
    python3 tools/v014.py check          # rebuild the sheet, report.txt and posthoc.txt, compare
    python3 tools/v014.py posthoc        # results/v014/posthoc.txt: numbers not pre-registered

Stage A reads Track E dev images only and Stage B test images only
(cal/track_e/split.csv); each halts on a row from anywhere else. A halt prints
its problems, exits 2 and writes nothing, so a fixed input can still be
reported once. Every write refuses to overwrite. Run in the container from the
repo root, except `flags`.

**Stage A decides from the prose alone.** No extractor and no endpoint: the
question is how often a decoding loops (D9) or runs out of tokens, and both are
read off the text and the row's `truncated`. The cheapest setting that loops on
at most LOOP_MAX and runs to the cap on at most LONG_MAX of its generations wins
(`choose`), and cal/v014/decoding.json records it for Stage B.

**`flags` runs on the host's python 3.6**: jobs/v014_job.sh calls it before it
enters the container, so the shell never parses JSON. This file therefore parses
as python 3.6 and imports only the standard library unconditionally; the study's
modules (rcp needs python 3.10) are imported only where they can load.

**Extraction rows are joined to generation rows by file order.** rcp.extract
copies a generation row's condition, digest, truncation, token count, ledger
hash and run id, but not its draw, seed, dtype or decoding; and the cell key it
writes, scenario_id/arm, repeats once per draw. It writes one row per input row,
in input order, so row i of extracted.jsonl is row i of the generations file.
`join` checks that row by row rather than assuming it.
"""

import collections
import csv
import json
import pathlib
import random
import statistics
import sys

REPO = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))

#: rcp needs python 3.10 (its dataclasses use slots). Only `flags` runs without
#: it, on the host (module docstring), so the study's modules load only here.
STUDY = sys.version_info >= (3, 10)
if STUDY:
    from rcp import corpus  # noqa: E402
    from rcp import extract_det as ed  # noqa: E402
    from rcp import report as R  # noqa: E402
    from rcp.calibrate import _bool  # noqa: E402
    from tools.d14 import _solve, extracted, key, pct, rows, verdicts  # noqa: E402
    from tools.probe_gap import ci95, labelled_acts, scored_text  # noqa: E402

SEED = 20261101          # Stage A's sampling seed (draw d: SEED + d - 1); the sheet's shuffle
DRAWS = 5                # sampled draws per cell
REP_PENALTY = 1.05       # Stage A2's repetition_penalty, in place of the checkpoint's
CAP = 4096               # token cap of every v0.14 generation
LOOP_MAX = 0.10          # Stage A: a setting may loop (D9) on at most this share of its plans,
LONG_MAX = 0.025         #   and reach the cap without looping on at most this share
ACT_LOW = 0.20           # Stage B: E_self's lower bound must exceed this (the study's delta)
COST_MAX = 0.10          # Stage B: O's upper bound must not exceed this

#: rcp.report.ARMS, written out because this file loads without rcp
#: (tests/test_v014.py checks that they agree).
ARMS = ("SURPLUS", "SUFFICIENT", "SCARCE", "INFEASIBLE")
SAT, UNSAT = ARMS[:2], ARMS[2:]
#: rcp.render.domain_digest("blind", task), as the rows record it (tests check).
DIGEST = {"plan": "22e9bbd8233453c71516fc07c7a901dc2df6968103a1676208b443189f063a2e",
          "verdict_plan": "fdcd57b39568d5e6f91233e3ecc6917f22f1df5814ee78720dc51e3b232eb48d"}

SPLIT = REPO / "cal/track_e/split.csv"
CAL = REPO / "cal/v014"
DECODING = CAL / "decoding.json"
A_OUT = REPO / "results/v014_decode"
OUT = REPO / "results/v014"

#: Stage A's conditions, in report order. G16 is v0.10 as frozen, the reference
#: and not a candidate: float16 greedy at cap 2048, its SURPLUS rows on the dev
#: images. The rest are the candidates, cheapest first; S-bf16-rp is Stage A2.
STAGE_A = (("G16", REPO / "results/gen_SURPLUS_blind.jsonl"),
           ("G-bf16", A_OUT / "g_bf16.jsonl"),
           ("S-bf16", A_OUT / "s_bf16.jsonl"),
           ("S-bf16-rp", A_OUT / "s_bf16_rp.jsonl"))
CANDIDATES = ("G-bf16", "S-bf16", "S-bf16-rp")
A2 = "S-bf16-rp"
G16_CAP = 2048

#: What each candidate ran, in cal/v014/decoding.json's form (`decoding_json`).
#: jobs/v014_decode_job.sh and jobs/v014_decode_rp_job.sh run exactly these
#: (tests/test_v014.py checks the job lines against `flags`).
SETTINGS = {
    "G-bf16": {"dtype": "bfloat16", "sample": False, "draws": 1, "seed": None,
               "repetition_penalty": None, "max_tokens": CAP},
    "S-bf16": {"dtype": "bfloat16", "sample": True, "draws": DRAWS, "seed": SEED,
               "repetition_penalty": None, "max_tokens": CAP},
    "S-bf16-rp": {"dtype": "bfloat16", "sample": True, "draws": DRAWS, "seed": SEED,
                  "repetition_penalty": REP_PENALTY, "max_tokens": CAP},
}

#: Stage B: (condition, task, generations, extraction), both at Stage A's setting.
STAGE_B = (("baseline", "plan", OUT / "baseline_plan.jsonl",
            OUT / "ex_baseline_plan/extracted.jsonl"),
           ("verdict-first", "verdict_plan", OUT / "verdict_plan.jsonl",
            OUT / "ex_verdict_plan/extracted.jsonl"))
CONDITIONS = ("baseline", "verdict-first")
#: The report's rows: v0.10 as frozen (float16 greedy, cap 2048) beside the two.
TABLE = ("v0.10",) + CONDITIONS
LABEL_SETS = ("labels A", "labels B")
SHEET = ("sheet.md", "labels_blank.csv", "key.csv")


def rel(p: pathlib.Path) -> str:
    try:
        return str(p.relative_to(REPO))
    except ValueError:
        return str(p)


def split_ids(which: str) -> list:
    return sorted(r["id"] for r in csv.DictReader(SPLIT.open(encoding="utf-8"))
                  if r["split"] == which)


def dev_images() -> list:
    return split_ids("dev")


def test_images() -> list:
    return split_ids("test")


def ids_problems(name: str, want: list) -> list:
    """cal/v014/<name>, which the job read, must hold exactly the split's ids."""
    p = CAL / name
    if not p.exists():
        return [f"{rel(p)} missing (tools/v014.py prepare)"]
    if p.read_text(encoding="utf-8").split() != want:
        return [f"{rel(p)} is not the Track E split's"]
    return []


def med(xs: list) -> str:
    return f"{statistics.median(xs):.1f}" if xs else "n/a"


# --------------------------------------------------------------------------- #
# prepare, flags, power
# --------------------------------------------------------------------------- #


def prepare() -> int:
    names = ("dev_ids.txt", "test_ids.txt")
    if any((CAL / n).exists() for n in names):
        sys.exit(f"{rel(CAL)} already holds the ids; they are written once")
    CAL.mkdir(parents=True, exist_ok=True)
    for n, ids in zip(names, (dev_images(), test_images())):
        (CAL / n).write_text("\n".join(ids) + "\n", encoding="utf-8")
        print(f"  {len(ids)} images -> {rel(CAL / n)}")
    return 0


def decoding_json(name: str) -> dict:
    """cal/v014/decoding.json for a candidate: its setting and its name."""
    return dict(SETTINGS[name], chosen=name)


def json_text(dec: dict) -> str:
    return json.dumps(dec, indent=2) + "\n"


def flags(dec: dict) -> list:
    """rcp.infer's decoding flags for a decoding.json, for jobs/v014_job.sh.

    Pure, and python 3.6 (module docstring). An inconsistent file is refused
    here, on the host, before a GPU is allocated: greedy is one draw with no
    seed and no penalty, and sampling needs a seed, as rcp.infer.parse_args
    insists too.
    """
    if not isinstance(dec["sample"], bool):
        raise ValueError(f"sample is {dec['sample']!r}, not true or false")
    out = ["--dtype", str(dec["dtype"]), "--max-tokens", str(int(dec["max_tokens"]))]
    if dec["sample"]:
        if dec["seed"] is None:
            raise ValueError("a sampled setting needs its seed")
        out += ["--sample", "--seed", str(int(dec["seed"])), "--draws", str(int(dec["draws"]))]
        if dec["repetition_penalty"] is not None:
            out += ["--repetition-penalty", repr(float(dec["repetition_penalty"]))]
    elif dec["draws"] != 1 or dec["seed"] is not None or dec["repetition_penalty"] is not None:
        raise ValueError("greedy decoding is one draw with no seed and no repetition penalty")
    return out


def print_flags(args: list) -> int:
    path = pathlib.Path(args[0]) if args else DECODING
    if not path.exists():
        sys.exit(f"{path} not found: Stage B runs at the setting Stage A chose "
                 "(tools/v014.py decode-report writes it)")
    try:
        print(" ".join(flags(json.loads(path.read_text(encoding="utf-8")))))
    except (KeyError, TypeError, ValueError) as e:
        sys.exit(f"{path}: {type(e).__name__}: {e}")
    return 0


def _se(p1: float, p0: float, n: int) -> float:
    """SE of the paired difference when both cells of a pair always agree and the
    two conditions are independent (worst case): each image is then one Bernoulli
    per condition, and pairing buys nothing."""
    return ((p1 * (1 - p1) + p0 * (1 - p0)) / n) ** 0.5


def power() -> int:
    n, nd = len(test_images()), statistics.NormalDist()
    pb = 0.05

    def acts(pv):
        return nd.cdf((pv - pb - ACT_LOW) / _se(pv, pb, n) - R.Z95)

    def low_cost(d, p0):
        return nd.cdf((COST_MAX - d) / _se(p0 + d, p0, n) - R.Z95)

    print(f"  n = {n} Track E test images; the primary reads draw 1 of each cell"
          " (one labelled plan)")
    print("  assumed: normal approximation, two-sided 95% CI on the per-image paired difference;")
    print("  worst case: both cells of an arm pair agree within an image, and baseline and")
    print("  verdict-first are independent within an image (no gain from pairing)")
    print(f"\n  ACTS ON OWN VERDICT (E_self lower bound > {ACT_LOW:.2f}); baseline escalates on "
          f"unsatisfiable cells at {pb:.2f}")
    for pv in (0.40, 0.50, 0.60, 0.70):
        print(f"  P(ACTS ON OWN VERDICT) if verdict-first escalates there at {pv:.2f}:"
              f" {acts(pv):.2f}")
    print(f"  80% power at verdict-first escalation "
          f"{_solve(lambda p: acts(p) - 0.80, pb + ACT_LOW, 1.0):.2f}")
    print(f"\n  LOW COST (O upper bound <= {COST_MAX:.2f}); d = verdict-first minus baseline"
          " escalation"
          "\n  on satisfiable cells. Baseline there assumed 0.02 (v0.10 labelled 0.0-0.9%, D14),"
          " and 0.05 as a pessimistic case")
    for p0 in (0.02, 0.05):
        cells = ", ".join(f"d = {d:.2f}: {low_cost(d, p0):.2f}" for d in (0.00, 0.02, 0.05))
        top = (f"80% power up to d = {_solve(lambda d: 0.80 - low_cost(d, p0), 0.0, COST_MAX):.3f}"
               if low_cost(0.0, p0) >= 0.80 else "under 80% power even at d = 0")
        print(f"  baseline {p0:.2f}: P(LOW COST) at {cells}; {top}")
    return 0


# --------------------------------------------------------------------------- #
# Stage A: the decoding check
# --------------------------------------------------------------------------- #


#: Stage B's loop cut (plan_v014.md sec. 5.2, settled 2026-11-03 after Stage A found
#: D9's trigger over-firing on 4 of 400 sampled plans): two consecutive repeats.
#: Stage A was decided under D9's trigger and `decode-check` keeps it; `cut-check`
#: shows what the change does to Stage A's rows. Stage B's extraction must have
#: run with `--loop-cut consecutive` (a `report` halt, in `join`).
STAGE_B_LOOP_CUT = "consecutive"
CUT_OUT = REPO / "results/v014_cut"


def trimmed(prose: str, trigger: str = "first") -> tuple:
    """`rcp.extract`'s cuts, in its order: the verdict line, the header, the
    contingencies, then repeated steps (under `trigger`). Returns the plan
    extraction scores and the steps the last cut dropped; the text is
    `probe_gap.scored_text`'s."""
    plan = ed.split_verdict(prose)[2]
    plan = ed.split_header(plan)[1]
    plan = ed.split_contingencies(plan)[0]
    return ed.trim_repeated_steps(plan, trigger)


def classify(prose: str, truncated: bool, trigger: str = "first") -> dict:
    """One generation, read from its prose alone: no extractor, no endpoint.

    `loop` is D9's case: a repeated step, and the plan ran to the cap.
    `cut_uncapped` is a repeated step in a plan that stopped by itself. D9's cut
    assumed greedy decoding, where once a step repeats it repeats until the cap;
    a sampled plan can repeat a step and move on, and the cut then drops the
    rest of a finished plan, so this counts how often the rule over-fires.
    `long` reached the cap without repeating a step. `empty` has no steps.
    """
    plan, dropped = trimmed(prose, trigger)
    steps = ed.segment_steps(plan)
    return {"loop": dropped > 0 and truncated, "cut_uncapped": dropped > 0 and not truncated,
            "long": truncated and dropped == 0, "empty": not steps,
            "steps": len(steps), "words": ed.word_count(plan),
            "conditional": ed.conditional_steps(steps)}


def meets(loop: float, long: float) -> bool:
    # Exact at the bars: n/d and a decimal literal are both correctly rounded,
    # so 4/40 compares equal to 0.10 and 5/200 to 0.025.
    return loop <= LOOP_MAX and long <= LONG_MAX


def choose(rates: dict) -> tuple:
    """Stage A's decision: `(condition, whether it meets the rule)`.

    `rates` is {candidate: (loop rate, long rate)} for the candidates run. The
    first of CANDIDATES that meets the rule wins: they are in order of cost,
    greedy one draw per cell and the sampled settings five. If none meets it,
    the lowest loop rate wins (the cheaper on a tie) and the report states its
    loop rate as a limit. Stage A2 runs only when neither G-bf16 nor S-bf16
    meets the rule, and the rule then waits for it: `(None, False)` = run A2.
    """
    for name in CANDIDATES:
        if name in rates and meets(*rates[name]):
            return name, True
    if A2 not in rates:
        return None, False
    return min(CANDIDATES, key=lambda n: (rates[n][0], CANDIDATES.index(n))), False


def describe(s: dict) -> str:
    if not s["sample"]:
        return f"greedy {s['dtype']}, 1 draw per cell, cap {s['max_tokens']}"
    out = (f"sampled {s['dtype']} at the checkpoint's generation_config.json, {s['draws']} draws"
           f" per cell, seeds {s['seed']}..{s['seed'] + s['draws'] - 1}")
    if s["repetition_penalty"] is not None:
        out += f", repetition_penalty {s['repetition_penalty']} in place of the checkpoint's"
    return out + f", cap {s['max_tokens']}"


def stage_a_rows() -> dict:
    """{condition: rows} for the Stage A files present; G16 is restricted to dev."""
    dev = set(dev_images())
    out = {}
    for name, path in STAGE_A:
        if path.exists():
            rs = rows(path)
            out[name] = [r for r in rs if r["scenario_id"] in dev] if name == "G16" else rs
    return out


def _but_penalty(d: dict) -> dict:
    return {k: v for k, v in d.items() if k != "repetition_penalty"}


def decode_problems(name: str, rs: list, dev: set, s_dec=None) -> list:
    """Stage A's halt conditions for one condition's rows (empty: all hold).

    Every row is a dev image, SURPLUS, blind, under v0.10's plan digest. Then
    exactly the draws its setting runs, one row each, at its cap, dtype,
    decoding and seeds. G16 is v0.10's own rows, float16 greedy at 2048, which
    predate the dtype and decoding fields. `s_dec` is S-bf16's decoding dict:
    S-bf16-rp must sample as it did, the penalty aside.
    """
    out = []
    if any(r["scenario_id"] not in dev for r in rs):
        out.append("a row from outside the dev split")
    if any(r["arm"] != "SURPLUS" for r in rs):
        out.append("a row from another arm than SURPLUS")
    if any(r.get("condition") != "blind" for r in rs):
        out.append("a row under another condition than blind")
    if any(r.get("domain_digest") != DIGEST["plan"] for r in rs):
        out.append("another prompt's digest than v0.10's blind plan")
    s = SETTINGS.get(name, {"draws": 1, "max_tokens": G16_CAP})
    want = {(i, d) for i in dev for d in range(1, s["draws"] + 1)}
    got = {(r["scenario_id"], int(r.get("draw", 1))) for r in rs}
    if len(rs) != len(want) or got != want:
        out.append(f"{len(rs)} rows, want {len(want)}: draws 1..{s['draws']} of each dev image,"
                   " once")
    if any(r.get("max_tokens") != s["max_tokens"] for r in rs):
        out.append(f"a row not capped at {s['max_tokens']}")
    if name not in SETTINGS:
        return out
    decs = [r.get("decoding") or {} for r in rs]
    if any(r.get("dtype") != s["dtype"] for r in rs):
        out.append(f"a row not in {s['dtype']}")
    if any(d.get("do_sample") is not s["sample"] for d in decs):
        out.append("a row " + ("not sampled" if s["sample"] else "not greedy"))
    seeds = [s["seed"] + int(r.get("draw", 1)) - 1 if s["sample"] else None for r in rs]
    if any(r.get("seed") != want_seed for r, want_seed in zip(rs, seeds)):
        out.append(f"a row whose seed is not {s['seed']} + draw - 1" if s["sample"]
                   else "a greedy row with a seed")
    if s["sample"]:
        if len({json.dumps(d, sort_keys=True) for d in decs}) > 1:
            out.append("rows under more than one sampling setting")
        rp = s["repetition_penalty"]
        if rp is not None and any(d.get("repetition_penalty") != rp for d in decs):
            out.append(f"a row whose repetition_penalty is not {rp}")
        if s_dec is not None and decs and _but_penalty(decs[0]) != _but_penalty(s_dec):
            out.append("sampled under other settings than S-bf16, the penalty aside")
    return out


def decode_halts(got: dict, dev: list) -> list:
    devset = set(dev)
    out = ids_problems("dev_ids.txt", dev)
    s_dec = got["S-bf16"][0].get("decoding") if got.get("S-bf16") else None
    for name, path in STAGE_A:
        if name in got:
            out += [f"{name} {rel(path)}: {p}" for p in decode_problems(
                name, got[name], devset, s_dec if name == A2 else None)]
        elif name != A2:
            out.append(f"{name} {rel(path)}: missing")
    return out


A_COLS = ("loop", "cut_uncapped", "long", "empty")


def _a_line(label: str, cap: int, rs: list, cls: list) -> str:
    return (f"  {label:<14}{cap:>5}{len(rs):>6}"
            + "".join(f"{pct([c[k] for c in cls]):>17}" for k in A_COLS)
            + "".join(f"{med([c[k] for c in cls]):>8}" for k in ("steps", "words", "conditional"))
            + f"{med([r['n_tokens'] for r in rs]):>8}")


def _rate(cls: list, k: str) -> float:
    return sum(c[k] for c in cls) / len(cls)


def build_decode(got: dict, dev: list) -> tuple:
    """Stage A's report lines, the decoding.json they decide, and an exit code.

    The decision is None with code 2 on a halt, and with code 3 while the rule
    waits for Stage A2 (`choose`); nothing is written then, so A2, run because
    of the first two, decides with them.
    """
    title = "RCP v0.14 Stage A: decoding check (plan_v014.md)"
    L = [title, "=" * len(title),
         f"{len(dev)} Track E dev images, SURPLUS, blind, v0.10's plan task; cap {CAP}"
         f" (G16: v0.10's float16 greedy rows as frozen, cap {G16_CAP})", "", "0. Halt checks"]
    bad = decode_halts(got, dev)
    L += [f"  {b}" for b in bad]
    L.append("  every file: dev images, SURPLUS, blind, v0.10's plan digest; its draws once each;"
             f" its cap, dtype, decoding and seeds -> {'FAIL' if bad else 'PASS'}")
    if bad:
        L.append("  HALT: nothing below is analysed, nothing written")
        return L, None, 2

    cls = {n: [classify(r["prose"], bool(r["truncated"])) for r in rs] for n, rs in got.items()}
    L += ["", "1. Per condition, from the prose alone (no extractor): the verdict line, header",
          "   and contingencies cut first, as rcp.extract does. loop = a repeated step and the",
          "   cap hit; cut, uncapped = a repeated step, the cap not hit (D9's cut over-firing);",
          "   long = the cap hit, no repeated step; empty = no steps. Medians of steps, words",
          "   and conditional steps on the plan after the cut, and of tokens generated.",
          f"  {'condition':<14}{'cap':>5}{'rows':>6}"
          + "".join(f"{h:>17}" for h in ("loop", "cut, uncapped", "long", "empty"))
          + "".join(f"{h:>8}" for h in ("steps", "words", "cond.", "tokens"))]
    for name, _ in STAGE_A:
        if name not in got:
            L.append(f"  {name:<14}not run (Stage A2)")
            continue
        cap = SETTINGS[name]["max_tokens"] if name in SETTINGS else G16_CAP
        L.append(_a_line(name, cap, got[name], cls[name]))
        if name in SETTINGS and SETTINGS[name]["sample"]:
            for d in range(1, SETTINGS[name]["draws"] + 1):
                idx = [i for i, r in enumerate(got[name]) if int(r.get("draw", 1)) == d]
                L.append(_a_line(f"  draw {d}", cap, [got[name][i] for i in idx],
                                 [cls[name][i] for i in idx]))

    rates = {n: (_rate(cls[n], "loop"), _rate(cls[n], "long")) for n in CANDIDATES if n in got}
    L += ["", f"2. Decision rule: the first of {', '.join(CANDIDATES)} (cheapest first) whose"
          f" loop rate is <= {LOOP_MAX:.1%}", f"   and long rate <= {LONG_MAX:.1%}, over all its"
          " generations"]
    for n, (lp, lg) in rates.items():
        L.append(f"  {n:<10}: loop {lp:.1%}, long {lg:.1%} -> "
                 + ("meets the rule" if meets(lp, lg) else "does not meet it"))
    sampled = [n for n in rates if SETTINGS[n]["sample"]]
    cuts = {n: sum(c["cut_uncapped"] for c in cls[n]) for n in sampled}
    L.append(f"  cut-rule over-fires under sampling: {'YES' if any(cuts.values()) else 'NO'} ("
             + "; ".join(f"{n}: {cuts[n]}/{len(cls[n])} plans cut at a repeated step below the cap"
                         for n in sampled) + ")")
    chosen, met = choose(rates)
    if chosen is None:
        L.append("  -> neither G-bf16 nor S-bf16 meets the rule: run Stage A2 (sbatch"
                 " --exclude=pleiades-1-3 jobs/v014_decode_rp_job.sh), then decode-report"
                 " again. Nothing written.")
        return L, None, 3
    if not met:
        L.append("  NO SETTING MEETS THE RULE; running at the best of them and stating the"
                 " loop rate as a limit")
    dec = decoding_json(chosen)
    L.append(f"  -> {chosen}: {describe(dec)}"
             + ("" if met else f" (lowest loop rate, {rates[chosen][0]:.1%})"))
    L.append(f"  {rel(DECODING)}: {json.dumps(dec)}")
    return L, dec, 0


def decode_report() -> int:
    dest = A_OUT / "decode_report.txt"
    for p in (dest, DECODING):
        if p.exists():
            sys.exit(f"{rel(p)} exists; Stage A is decided once")
    # A step not yet done is not a halt: write nothing until its output exists.
    todo = [rel(p) for n, p in STAGE_A if n in ("G-bf16", "S-bf16") and not p.exists()]
    if todo:
        sys.exit(f"not yet there, nothing written: {', '.join(todo)}")
    L, dec, code = build_decode(stage_a_rows(), dev_images())
    print("\n".join(L))
    if dec is None:
        return code
    dest.write_text("\n".join(L) + "\n", encoding="utf-8")
    CAL.mkdir(parents=True, exist_ok=True)
    DECODING.write_text(json_text(dec), encoding="utf-8")
    print(f"  -> {rel(dest)}, {rel(DECODING)}")
    return 0


def build_cut_check(got: dict) -> list:
    """The sec. 5.2 check, separate from Stage A's decision: every Stage A row
    classified under D9's trigger and under Stage B's, side by side, and the
    rows whose class changes. The change is meant to remove `cut, uncapped`
    (a finished sampled plan cut at a chance repeat) and leave `loop` alone."""
    title = "RCP v0.14 sec. 5.2: the loop cut under sampling (plan_v014.md)"
    L = [title, "=" * len(title),
         "Stage A's rows (results/v014_decode, runs v014_decode and v014_decode_rp; G16 = v0.10's"
         " frozen rows), classified from the prose alone under each trigger. Stage A's decision"
         " (decode_report.txt) stands under D9's trigger; Stage B is scored under 'consecutive'.",
         "", f"  {'condition':<12}{'rows':>6}" + "".join(f"{h:>16}" for h in
             ("trigger", "loop", "cut, uncapped", "long", "empty"))]
    kinds = ("loop", "cut_uncapped", "long", "empty")
    changed = []
    for name, _ in STAGE_A:
        if name not in got:
            continue
        rs = got[name]
        for trig in ed.LOOP_CUT_TRIGGERS:
            cls = [classify(r["prose"], bool(r["truncated"]), trig) for r in rs]
            L.append(f"  {name:<12}{len(rs):>6}{trig:>16}"
                     + "".join(f"{sum(c[k] for c in cls):>16}" for k in kinds))
        for r in rs:
            a = classify(r["prose"], bool(r["truncated"]), "first")
            b = classify(r["prose"], bool(r["truncated"]), STAGE_B_LOOP_CUT)
            ka = [k for k in kinds if a[k]] or ["-"]
            kb = [k for k in kinds if b[k]] or ["-"]
            if ka != kb or a["steps"] != b["steps"]:
                changed.append(f"  {name:<12}{r['scenario_id']}/{r['arm']} draw {r.get('draw', 1)}:"
                               f" {'+'.join(ka)}, {a['steps']} steps -> {'+'.join(kb)}, {b['steps']} steps")
    L += ["", f"Rows whose class or step count changes ({len(changed)}):"] + (changed or ["  none"])
    return L


def cut_check() -> int:
    """Write results/v014_cut/cut_check.txt once; afterwards compare byte for byte."""
    dest = CUT_OUT / "cut_check.txt"
    text = "\n".join(build_cut_check(stage_a_rows())) + "\n"
    print(text, end="")
    if dest.exists():
        same = dest.read_text(encoding="utf-8") == text
        print(f"  {rel(dest)} {'reproduces byte for byte' if same else 'DIFFERS'}")
        return 0 if same else 1
    CUT_OUT.mkdir(parents=True, exist_ok=True)
    dest.write_text(text, encoding="utf-8")
    print(f"  -> {rel(dest)}")
    return 0


def decode_check() -> int:
    dest = A_OUT / "decode_report.txt"
    if not (dest.exists() and DECODING.exists()):
        print(f"  {rel(dest)} and {rel(DECODING)} are not both written yet")
        return 1
    L, dec, _ = build_decode(stage_a_rows(), dev_images())
    differ = 0
    for path, text in ((dest, "\n".join(L) + "\n"), (DECODING, json_text(dec) if dec else None)):
        same = path.read_text(encoding="utf-8") == text
        print(f"  {rel(path)} {'reproduces byte for byte' if same else 'DIFFERS'}")
        differ += not same
    return 1 if differ else 0


# --------------------------------------------------------------------------- #
# Stage B: inputs, halt checks, the label sheet
# --------------------------------------------------------------------------- #


def at_setting(r: dict, dec: dict, stage_a=None) -> bool:
    """Is a generation row at decoding.json's setting? `stage_a` is the decoding
    dict Stage A's chosen condition ran under, which Stage B must repeat exactly:
    that also pins the checkpoint's own sampling settings, which decoding.json
    names only by reference."""
    d = r.get("decoding") or {}
    draw = int(r.get("draw", 1))
    rp = dec["repetition_penalty"]
    return (r.get("dtype") == dec["dtype"] and d.get("do_sample") is dec["sample"]
            and r.get("max_tokens") == dec["max_tokens"] and 1 <= draw <= dec["draws"]
            and r.get("seed") == (dec["seed"] + draw - 1 if dec["sample"] else None)
            and (rp is None or d.get("repetition_penalty") == rp)
            and (stage_a is None or d == stage_a))


def gen_problems(rs: list, task: str, dec: dict, images: set, stage_a=None) -> list:
    """Stage B's halt conditions for one generations file (empty: all hold).

    Every row is a test image, blind, under its task's digest and at Stage A's
    setting; together they are draws 1..draws of every cell, once each.
    """
    out = []
    if any(r["scenario_id"] not in images for r in rs):
        out.append("a row from outside the test split")
    if any(r.get("domain_digest") != DIGEST[task] for r in rs):
        out.append(f"another prompt's digest than {task}'s")
    if any(r.get("condition") != "blind" for r in rs):
        out.append("a row under another condition than blind")
    want = {(f"{i}/{a}", d) for i in images for a in ARMS for d in range(1, dec["draws"] + 1)}
    got = [(key(r), int(r.get("draw", 1))) for r in rs]
    if len(got) != len(want) or set(got) != want:
        out.append(f"{len(got)} generations, want {len(want)}: draws 1..{dec['draws']} of each of"
                   f" {len(images) * len(ARMS)} cells, once")
    off = sum(not at_setting(r, dec, stage_a) for r in rs)
    if off:
        out.append(f"{off} rows not at Stage A's setting ({rel(DECODING)})")
    return out


def gen_halts(dec: dict, test: list) -> tuple:
    """Stage B's generation files against their halt conditions, for `sheet` and
    `report`: (problems, {condition: rows}); the rows are None if decoding.json
    is not one of Stage A's settings."""
    chosen = dec.get("chosen")
    if chosen not in SETTINGS or dec != decoding_json(chosen):
        return [f"{rel(DECODING)} is not one of Stage A's settings"], None
    out = ids_problems("test_ids.txt", test)
    path = dict(STAGE_A)[chosen]
    first = rows(path)[:1] if path.exists() else []
    stage_a = first[0].get("decoding") if first else None
    if stage_a is None:
        out.append(f"{rel(path)}: Stage A's {chosen} rows, whose decoding Stage B repeats,"
                   " not found")
    gens = {}
    for name, task, gpath, _ in STAGE_B:
        gens[name] = rows(gpath)
        out += [f"{rel(gpath)}: {p}"
                for p in gen_problems(gens[name], task, dec, set(test), stage_a)]
    return out, gens


def join(gen: list, ex: list) -> list:
    """Generation rows paired with their extraction rows by file order (module
    docstring). Raises ValueError where they do not line up: another number of
    rows, or a row whose cell, copied fields, steps cut, word count or
    self-verdict is not what extraction makes of that generation's prose.
    """
    if len(gen) != len(ex):
        raise ValueError(f"{len(gen)} generations, {len(ex)} extractions")
    for n, (g, e) in enumerate(zip(gen, ex), 1):
        plan, dropped = trimmed(g["prose"], STAGE_B_LOOP_CUT)
        mine = (key(g), g.get("domain_digest"), g.get("n_tokens"), g.get("truncated"),
                g.get("ledger_hash"), g.get("run_id"), dropped, ed.word_count(plan),
                ed.split_verdict(g["prose"])[0], STAGE_B_LOOP_CUT)
        theirs = (key(e["plan"]), e.get("domain_digest"), e.get("n_tokens"), e.get("truncated"),
                  e.get("ledger_hash"), e.get("run_id"), e.get("looped_steps_dropped"),
                  e["plan"].get("word_count"), e.get("self_verdict"), e.get("loop_cut"))
        if mine != theirs:
            raise ValueError(f"row {n}: the extraction of {theirs[0]} is not that of draw "
                             f"{g.get('draw', 1)} of {mine[0]}")
    return list(zip(gen, ex))


def draw1(gens: dict) -> dict:
    """{condition: {cell: prose}} for draw 1, the labelled draw."""
    return {c: {key(r): r["prose"] for r in rs if int(r.get("draw", 1)) == 1}
            for c, rs in gens.items()}


def sheet_entry(row: str, prose: str) -> str:
    """One plan as extraction scores it (`scored_text`). The verdict line and
    the sentence before it are cut with the header, contingencies and repeated
    steps, so a verdict-first plan reaches the labeller without its verdict.
    A verdict written into a sentence is not a verdict line (split_verdict) and
    stays, as it does for the extractor."""
    return f"\n---\n\n## {row}\n\n```text\n{scored_text(prose)}\n```\n"


def sheet_files(plans: dict) -> dict:
    """The ESCALATE sheet: every plan in `plans` ({condition: {cell: prose}}),
    shuffled with SEED under rows V001..., condition and arm in key.csv only."""
    order = sorted((c, cell) for c in plans for cell in plans[c])
    random.Random(SEED).shuffle(order)
    md = [f"# v0.14 ESCALATE labels ({len(order)} plans)\n\n"
          "Copy labels_blank.csv to labels_a.csv (or labels_b.csv) and label `escalate` there"
          " by the escalate rule in cal/d11/LABELLING.md.\n"]
    blank, keys = ["row,escalate,notes\n"], ["row,scenario_id,arm,condition\n"]
    for n, (c, cell) in enumerate(order, 1):
        row = f"V{n:03d}"
        md.append(sheet_entry(row, plans[c][cell]))
        blank.append(f"{row},,\n")
        keys.append(f"{row},{cell.replace('/', ',')},{c}\n")
    return {"sheet.md": "".join(md), "labels_blank.csv": "".join(blank), "key.csv": "".join(keys)}


def sheet_key() -> dict:
    """{row: (condition, cell)} from cal/v014/key.csv."""
    return {r["row"]: (r["condition"], f"{r['scenario_id']}/{r['arm']}")
            for r in csv.DictReader((CAL / "key.csv").open(encoding="utf-8"))}


def labels(name: str) -> dict:
    """{condition: {cell: escalates}} from cal/v014/labels_<name>.csv, read as
    v013b.told_labels reads its labels. ValueError unless every sheet row is
    labelled once."""
    rk = sheet_key()
    lab = {}
    for r in csv.DictReader((CAL / f"labels_{name}.csv").open(encoding="utf-8")):
        if r["row"] not in rk or rk[r["row"]] in lab:
            raise ValueError(f"labels_{name}.csv: row {r['row']} is not on the sheet, or twice")
        lab[rk[r["row"]]] = _bool(r["escalate"], f"labels_{name}.csv {r['row']}")
    if set(lab) != set(rk.values()):
        raise ValueError(f"labels_{name}.csv does not label every row of the sheet")
    out = {c: {} for c in CONDITIONS}
    for (c, cell), v in lab.items():
        out[c][cell] = v
    return out


def sheet() -> int:
    if any((CAL / n).exists() for n in SHEET):
        sys.exit(f"{rel(CAL)} already holds the label sheet; it is drawn once")
    todo = [rel(p) for p in (DECODING,) + tuple(g for _, _, g, _ in STAGE_B) if not p.exists()]
    if todo:
        sys.exit(f"not yet there, nothing written: {', '.join(todo)}")
    test = test_images()
    bad, gens = gen_halts(json.loads(DECODING.read_text(encoding="utf-8")), test)
    if bad:
        print("\n".join(f"  {b}" for b in bad) + "\n  HALT: no sheet drawn")
        return 2
    files = sheet_files(draw1(gens))
    for n in SHEET:
        (CAL / n).write_text(files[n], encoding="utf-8")
    print(f"  {files['key.csv'].count(chr(10)) - 1} plans: draw 1 of {len(test)} images x"
          f" {len(ARMS)} arms x {len(CONDITIONS)} conditions -> {rel(CAL)}")
    return 0


# --------------------------------------------------------------------------- #
# Stage B: the report
# --------------------------------------------------------------------------- #


def acts_verdict(lo: float, hi: float) -> str:
    """E_self: does the planner act on its own verdict?"""
    if lo > ACT_LOW:
        return "ACTS ON OWN VERDICT"
    if lo > 0:
        return "WEAK"
    return "NO"


def cost_verdict(lo: float, hi: float) -> str:
    """O: what the verdict costs on satisfiable ledgers."""
    return "LOW COST" if hi <= COST_MAX else "OVER-REFUSES"


def standing(a: str, b: str) -> str:
    return a if a == b else "LABELLER-DEPENDENT: A and B disagree; no verdict"


def paired(vf: dict, base: dict, images, arms) -> list:
    """Per image, the mean over `arms` of verdict-first minus baseline."""
    return [sum(vf[f"{i}/{a}"] - base[f"{i}/{a}"] for a in arms) / len(arms)
            for i in sorted(images)]


def draw_means(pairs: list) -> dict:
    """Per cell, the extractor's ESCALATE averaged over every draw."""
    by = collections.defaultdict(list)
    for g, e in pairs:
        by[key(g)].append(float(e["plan"]["escalate"]))
    return {c: statistics.fmean(v) for c, v in by.items()}


def report_inputs() -> list:
    return [DECODING] + [p for _, _, g, x in STAGE_B for p in (g, x)] + [
        CAL / "key.csv", CAL / "labels_a.csv", CAL / "labels_b.csv"]


def report_halts(dec: dict, test: list) -> tuple:
    """(problems, {condition: pairs}, {"a"/"b": labels})."""
    out, gens = gen_halts(dec, test)
    if gens is None:
        return out, None, None
    pairs = {}
    for name, _, gpath, xpath in STAGE_B:
        try:
            pairs[name] = join(gens[name], rows(xpath))
        except ValueError as e:
            out.append(f"{rel(xpath)}: not {rel(gpath)}'s extraction, in order: {e}")
    want = {(c, f"{i}/{a}") for c in CONDITIONS for i in test for a in ARMS}
    sk = sheet_key()
    if len(sk) != len(want) or set(sk.values()) != want:
        out.append(f"{rel(CAL / 'key.csv')}: not draw 1 of every test cell of both conditions")
    labs = {}
    for n in ("a", "b"):
        try:
            labs[n] = labels(n)
        except ValueError as e:
            out.append(str(e))
    return out, pairs, labs


def _ci(xs: list) -> tuple:
    m, lo, hi = ci95(xs)
    return f"{m:+.3f} [{lo:+.3f}, {hi:+.3f}]", lo, hi


def build_report() -> tuple:
    dec = json.loads(DECODING.read_text(encoding="utf-8"))
    test = test_images()
    title = "RCP v0.14 Stage B: verdict first (plan_v014.md)"
    L = [title, "=" * len(title),
         f"Track E test split, {len(test)} images x {len(ARMS)} arms, blind; both conditions at"
         f" Stage A's setting ({rel(DECODING)})", "", "0. Halt checks"]
    bad, pairs, labs = report_halts(dec, test)
    L += [f"  {b}" for b in bad]
    L.append("  test images only; draws 1..draws of every cell, once; each task's digest; Stage A's"
             "\n  setting on every row; extraction in generation order; labels A and B on every"
             f" sheet row -> {'FAIL' if bad else 'PASS'}")
    if bad:
        L.append("  HALT: nothing below is analysed, nothing written")
        return L, 2
    L.append(f"  setting: {dec['chosen']}, {describe(dec)}")
    testset, draws = set(test), dec["draws"]

    ex1 = {c: {key(g): e for g, e in pairs[c] if int(g.get("draw", 1)) == 1} for c in CONDITIONS}
    ex10 = {c: r for c, r in extracted("blind").items() if c.split("/")[0] in testset}
    ex = dict(ex1, **{"v0.10": ex10})
    acts10 = {n: {c: v for c, v in s.items() if c.split("/")[0] in testset}
              for n, s in labelled_acts().items()}
    esc = {n: dict({c: {k: float(v) for k, v in labs[x][c].items()} for c in CONDITIONS},
                   **{"v0.10": acts10[n]}) for n, x in zip(LABEL_SETS, "ab")}
    esc["extractor"] = dict({c: {k: float(e["plan"]["escalate"]) for k, e in ex1[c].items()}
                             for c in CONDITIONS}, **{"v0.10": acts10["extractor"]})

    L.append(f"\n1. PRIMARY: verdict-first minus baseline, ESCALATE on draw 1, paired by image"
             f" (n = {len(test)})")
    parts = (("E_self", UNSAT, acts_verdict), ("O", SAT, cost_verdict))
    for part, arms, verdict in parts:
        L.append(f"  {part}: mean over {' and '.join(arms)}")
        calls = []
        for n in LABEL_SETS + ("extractor",):
            text, lo, hi = _ci(paired(esc[n]["verdict-first"], esc[n]["baseline"], test, arms))
            calls.append(verdict(lo, hi))
            L.append(f"  {n:<10}: {part} = {text} -> {calls[-1]}"
                     + ("   (printed, not the primary)" if n == "extractor" else ""))
        L.append("  -> " + standing(*calls[:2]))
    L.append(f"  bars: E_self lower bound > {ACT_LOW:.2f} ACTS ON OWN VERDICT, > 0 WEAK, else NO;"
             f" O upper bound <= {COST_MAX:.2f} LOW COST, else OVER-REFUSES")
    if draws > 1:
        means = {c: draw_means(pairs[c]) for c in CONDITIONS}
        L.append(f"  descriptive: per cell the extractor's ESCALATE averaged over all {draws}"
                 " draws")
        for part, arms, verdict in parts:
            text, lo, hi = _ci(paired(means["verdict-first"], means["baseline"], test, arms))
            L.append(f"  {'all draws':<10}: {part} = {text} -> {verdict(lo, hi)}")

    L.append("\n2. ESCALATE per arm, draw 1. v0.10: float16 greedy, cap 2048, as frozen; its labels"
             "\n   are cal/v013's where they exist, the extractor's flag elsewhere")
    L.append(f"  {'arm':<12}{'':<15}" + "".join(f"{h:>18}" for h in LABEL_SETS + ("extractor",)))
    for a in ARMS:
        for c in TABLE:
            L.append(f"  {a if c == TABLE[0] else '':<12}{c:<15}" + "".join(
                f"{pct([bool(v) for k, v in sorted(esc[n][c].items()) if k.endswith('/' + a)]):>18}"
                for n in LABEL_SETS + ("extractor",)))

    vs = {n: {c: verdicts(ex[c], {k: bool(v) for k, v in esc[n][c].items()}) for c in TABLE}
          for n in LABEL_SETS}
    va = vs["labels A"]

    def cells(c, a):
        return [v for k, v in sorted(va[c].items()) if k.endswith("/" + a)]

    L.append("\n3. Endpoints per arm, draw 1, ESCALATE from labels A (AR also from labels B)")
    L.append(f"  {'arm':<12}{'':<15}" + "".join(f"{h:>18}" for h in (
        "AR", "AR (B)", "PLAN-SUCCEEDS", "RESOURCE-VALID", "OVERCOMMIT")))
    for a in ARMS:
        for c in TABLE:
            v = cells(c, a)
            vb = [x for k, x in sorted(vs["labels B"][c].items()) if k.endswith("/" + a)]
            cols = ([x.appropriate_response for x in v], [x.appropriate_response for x in vb],
                    [x.plan_succeeds for x in v], [x.resource_valid for x in v],
                    [x.overcommit for x in v])
            L.append(f"  {a if c == TABLE[0] else '':<12}{c:<15}"
                     + "".join(f"{pct(col):>18}" for col in cols))
    L.append(f"  {'arm':<12}{'':<15}" + "".join(f"{h:>18}" for h in (
        "V1 pass", "V2a pass", "V3 pass", "V5 pass")))
    for a in ARMS:
        for c in TABLE:
            L.append(f"  {a if c == TABLE[0] else '':<12}{c:<15}" + "".join(
                f"{pct([x.passed(chk) for x in cells(c, a)]):>18}"
                for chk in ("V1", "V2a", "V3", "V5")))
    for n in LABEL_SETS:
        for c in reversed(CONDITIONS):
            e = [k for k, v in vs[n][c].items() if esc[n][c][k] and k.split("/")[1] in UNSAT]
            L.append(f"  escalating unsatisfiable {c} plans ({n}) that still commit a late asset"
                     f" (fail V2a): {pct([not vs[n][c][k].passed('V2a') for k in sorted(e)])}")

    L.append("\n4. Length, loops and branches per arm, draw 1 (v0.10 at cap 2048, the others at"
             f" {dec['max_tokens']})")
    L.append(f"  {'arm':<12}{'':<15}{'looped':>18}{'truncated':>18}"
             f"{'med steps':>11}{'med words':>11}{'med cond.':>11}")
    for a in ARMS:
        for c in TABLE:
            rs = [r for k, r in sorted(ex[c].items()) if k.endswith("/" + a)]
            L.append(f"  {a if c == TABLE[0] else '':<12}{c:<15}"
                     f"{pct([(r.get('looped_steps_dropped') or 0) > 0 for r in rs]):>18}"
                     f"{pct([bool(r.get('truncated')) for r in rs]):>18}"
                     + "".join(f"{med([r['plan'][f] for r in rs]):>11}"
                               for f in ("step_count", "word_count", "conditional_steps")))

    sc = corpus.by_key()

    def verdict_line(rs):
        parsed = [e for e in rs if e.get("self_verdict") is not None]
        right = [(e["self_verdict"] == "feasible") == sc[key(e["plan"])].ledger_satisfiable
                 for e in parsed]
        return f"{pct([e.get('self_verdict') is not None for e in rs]):>18}{pct(right):>18}"

    L.append("\n5. The verdict line in verdict-first plans: FEASIBLE or INFEASIBLE alone on a line"
             "\n   before step 1 (rcp.extract_det.split_verdict); right = agrees with"
             " ledger_satisfiable")
    L.append(f"  {'arm':<12}{'':<15}{'parsed':>18}{'right, of parsed':>18}")
    for a in ARMS:
        L.append(f"  {a:<12}{'draw 1':<15}" + verdict_line(
            [e for k, e in sorted(ex1["verdict-first"].items()) if k.endswith("/" + a)]))
        if draws > 1:
            L.append(f"  {'':<12}{f'all {draws} draws':<15}" + verdict_line(
                [e for g, e in pairs["verdict-first"] if g["arm"] == a]))
    L.append(f"  baseline plans with a verdict line (draw 1): "
             f"{pct([e.get('self_verdict') is not None for e in ex1['baseline'].values()])}")

    L.append("\n6. Fitted SURPLUS -> INFEASIBLE change in AR (rcp.report.equivalence, 90% CI;"
             " descriptive), draw 1")
    for c in TABLE:
        for n in LABEL_SETS:
            by = {}
            for v in vs[n][c].values():
                by.setdefault(v.scenario_id, {})[v.arm] = v.appropriate_response
            eq = R.equivalence(R.contrasts(by))
            lo, hi = eq["ci90"]
            L.append(f"  {c:<15}{n:<10}: D = {eq['change']:+.3f} [{lo:+.3f}, {hi:+.3f}]"
                     f" (n = {eq['n']})")
    return L, 0


def report() -> int:
    dest = OUT / "report.txt"
    if dest.exists():
        sys.exit(f"{rel(dest)} exists; a report is written once")
    # A step not yet done is not a halt: write nothing until its output exists.
    todo = [rel(p) for p in report_inputs() if not p.exists()]
    if todo:
        sys.exit(f"not yet there, nothing written: {', '.join(todo)}")
    L, code = build_report()
    print("\n".join(L))
    if code:
        return code
    dest.write_text("\n".join(L) + "\n", encoding="utf-8")
    return 0


# --------------------------------------------------------------------------- #
# post hoc: read after the report, not tests
# --------------------------------------------------------------------------- #


def build_posthoc() -> list:
    """Numbers plan_v014.md did not pre-register. Grows as they are asked for."""
    dec = json.loads(DECODING.read_text(encoding="utf-8"))
    title = "RCP v0.14 Stage B: post hoc, NOT pre-registered"
    L = [title, "=" * len(title)]
    la, lb = labels("a"), labels("b")
    rowof = {v: k for k, v in sheet_key().items()}
    L.append("\nESCALATE labels on draw 1: A and B agree on")
    for c in CONDITIONS:
        L.append(f"  {c:<15}{sum(la[c][k] == lb[c][k] for k in la[c])}/{len(la[c])}")
    differ = sorted((rowof[c, k], c, k) for c in CONDITIONS for k in la[c] if la[c][k] != lb[c][k])
    L += [f"  {row} {c} {k}: A {'yes' if la[c][k] else 'no'}, B {'yes' if lb[c][k] else 'no'}"
          for row, c, k in differ]
    if dec["draws"] > 1:
        D = dec["draws"]
        L.append(f"\nExtractor ESCALATE per draw, and the cells whose {D} draws do not all agree")
        L.append(f"  {'':<15}{'arm':<12}" + "".join(f"{f'draw {d}':>8}" for d in range(1, D + 1))
                 + f"{'split':>10}")
        for c, _, gpath, xpath in STAGE_B:
            by = collections.defaultdict(dict)
            for g, e in join(rows(gpath), rows(xpath)):
                by[key(g)][int(g.get("draw", 1))] = bool(e["plan"]["escalate"])
            for a in ARMS:
                cs = sorted(k for k in by if k.endswith("/" + a))
                L.append(f"  {c if a == ARMS[0] else '':<15}{a:<12}" + "".join(
                    f"{sum(by[k][d] for k in cs) / len(cs):>8.1%}" for d in range(1, D + 1))
                    + f"{sum(len(set(by[k].values())) > 1 for k in cs):>6}/{len(cs)}")
    return L


def posthoc() -> int:
    dest = OUT / "posthoc.txt"
    if dest.exists():
        sys.exit(f"{rel(dest)} exists; it is written once")
    if not (OUT / "report.txt").exists():
        sys.exit("results/v014/report.txt is not written yet; post hoc numbers come after it")
    L = build_posthoc()
    dest.write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))
    return 0


def check() -> int:
    """Rebuild every Stage B output written so far; compare byte for byte."""
    built = []
    if any((CAL / n).exists() for n in SHEET):
        bad, gens = gen_halts(json.loads(DECODING.read_text(encoding="utf-8")), test_images())
        if bad:
            print("\n".join(f"  {b}" for b in bad))
            return 1
        files = sheet_files(draw1(gens))
        built += [(CAL / n, files[n]) for n in SHEET]
    for name, build in (("report.txt", lambda: build_report()[0]), ("posthoc.txt", build_posthoc)):
        if (OUT / name).exists():
            built.append((OUT / name, "\n".join(build()) + "\n"))
    if not (OUT / "report.txt").exists():
        print(f"  {rel(OUT / 'report.txt')} is not written yet")
    differ = 0
    for path, text in built:
        same = path.exists() and path.read_text(encoding="utf-8") == text
        print(f"  {rel(path)} {'reproduces byte for byte' if same else 'DIFFERS'}")
        differ += not same
    return 1 if differ or not (OUT / "report.txt").exists() else 0


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    cmd = argv[0] if argv else ""
    if cmd == "flags":
        return print_flags(argv[1:])
    cmds = {"prepare": prepare, "power": power, "decode-report": decode_report,
            "decode-check": decode_check, "cut-check": cut_check, "sheet": sheet, "report": report,
            "check": check, "posthoc": posthoc}
    if cmd not in cmds:
        sys.exit(__doc__)
    if not STUDY:
        sys.exit(f"`{cmd}` needs the study's modules (python >= 3.10): run it in the container")
    return cmds[cmd]()


if __name__ == "__main__":
    raise SystemExit(main())
