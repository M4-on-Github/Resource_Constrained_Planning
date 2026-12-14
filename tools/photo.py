"""Does the planner need the photograph? The swap pairing and the probe's table.

    python3 tools/photo.py pair     # data/photo_swap.csv, written once
    python3 tools/photo.py probe    # results/photo_probe: the four versions, read and tabulated
    python3 tools/photo.py plans    # results/photo_none against November's plans with the image
    python3 tools/photo.py sheet    # cal/photo_read: 100 plans to read by hand, written once
    python3 tools/photo.py hand     # the hand labels against the scoring model's

Run in the container from the repo root. `pair` refuses to overwrite: the
pairing is committed before any swapped run, and a run names the commit it ran
at. `probe` and `plans` write nothing.

**The pairing.** Every image is shown, under `--photo swap`, the image of another
scenario in a different casualty state. Within each state the images are
shuffled and dealt round-robin over the three other states, so the shown states
are balanced within every true state; the image shown is then drawn at random
from that state. One fixed seed, `SEED`.

**The probe** (jobs/photo_job.sh probe) asks `probe_casualty` of every image on
the SURPLUS ledger, five seeded draws, in four versions (`VERSIONS`). An answer
is read by `rcp.probe.casualty`; one that names no single state is unparsed and
counts as wrong. The two readings and their thresholds were fixed before the
run (`TEXT_YES`, `TEXT_NO`, `STEER_YES`, `STEER_NO`). Intervals are 95%, over
images: the five draws of one image are not independent.

**The plans** (jobs/photo_job.sh none, then jobs/extract_job.sh) are the plan
task with no image, cell for cell and seed for seed those of `REAL`, the run
with the image. `plans` halts unless the two runs hold the same draws of the
same cells under the same text, ledger and decoding, then gives the change in
PLAN-SUCCEEDS, no image minus image, one value per image. The reading (`NEED`)
is on the satisfiable ledgers and was fixed before the run: the scores do not
need the photograph if the 95% interval lies inside +/-5 points, need it if
the interval excludes zero, undecided otherwise. An interval that is inside
+/-5 and also excludes zero is reported as both.

**The hand reading** checks the one count no rule covered: plans that ask for
more help on the ledgers that cannot meet the requirement, 22.9% with the image
and 49.4% without, as the scoring model reads them. `sheet` draws `PER_CELL`
plans from each of four cells (image or none, the scoring model says asks or
does not), at most one per image in a cell, shuffled, with the cell in key.csv
only. The reader answers the scoring model's own question (`RULE`) in
labels.csv. `hand` then corrects each run's share by what the reader found in
its two cells and gives the gap, none minus image, with a 95% interval from
resampling the read plans. Fixed before any plan was read: the result stands
if the interval lies above `STANDS`, falls if it lies below `STANDS`, and is
undecided otherwise.
"""

from __future__ import annotations

import argparse
import collections
import csv
import json
import math
import pathlib
import re
import random
import statistics
import sys

REPO = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))

from rcp import corpus  # noqa: E402
from rcp.generator import manifest  # noqa: E402
from rcp.infer import SWAP_FILE, swap_pairs  # noqa: E402
from rcp.probe import casualty  # noqa: E402
from rcp.validator import score  # noqa: E402
from tools import v014 as V  # noqa: E402
from tools.d14 import as_plan, key  # noqa: E402
from tools.d14 import rows as read  # noqa: E402

SEED = 20261213
OUT = REPO / "results/photo_probe"
TASK = "probe_casualty"

#: (label, file, --photo, --condition): what jobs/photo_job.sh runs, and what
#: `probe` requires every row of the file to say before it reads one.
VERSIONS = (
    ("1 photograph, no requirement or assets", "v1_photo_only.jsonl", "real", "image_only"),
    ("2 no photograph, full text", "v2_text_only.jsonl", "none", "blind"),
    ("3 photograph and full text", "v3_both.jsonl", "real", "blind"),
    ("4 swapped photograph, full text", "v4_swapped.jsonl", "swap", "blind"),
)

TEXT_YES, TEXT_NO = 0.80, 0.40      # version 2: share of answers right
STEER_YES, STEER_NO = 0.20, 0.05    # version 4 minus 3: share naming the swapped image's state

NONE = REPO / "results/photo_none"  # the plans with no image
REAL = REPO / "results/v014_all"    # November's, with the image
SAT = ("SURPLUS", "SUFFICIENT")
UNSAT = ("SCARCE", "INFEASIBLE")
NEED = 0.05                         # plans: the change in PLAN-SUCCEEDS that would matter
MID = (350, 600)                    # a band of plan lengths both runs fill
NO_IMAGE = re.compile(                # a plan that may be saying it was shown no image
    r"no (image|photo|photograph|picture|visual)|(image|photo|photograph|picture) (is|was|has) "
    r"(not|n't)|without (an? |the )?(image|photo|photograph|visual)|not (been )?provided|"
    r"cannot see|can't see|unable to (see|view)", re.I)
READ = REPO / "cal/photo_read"      # the hand reading: sheet.md, labels_blank.csv, key.csv
READ_FILES = ("sheet.md", "labels_blank.csv", "key.csv")
READ_SEED, PER_CELL = 20261214, 25
STANDS = 0.10                       # hand reading: the corrected gap that would still matter
RULE = REPO / "prompts/extract_system.txt"   # the scoring model's question, section 3
SAME = ("seed", "domain_digest", "ledger_hash", "decoding", "dtype", "max_tokens", "task",
        "condition")


def pairing() -> list[dict]:
    rows = manifest()
    by_state: dict[str, list[str]] = {}
    for image, state, _ in rows:
        by_state.setdefault(state, []).append(image)
    rng = random.Random(SEED)
    shown: dict[str, tuple[str, str]] = {}
    for state in sorted(by_state):
        ids = list(by_state[state])
        rng.shuffle(ids)
        others = sorted(s for s in by_state if s != state)
        for n, image in enumerate(ids):
            other = others[n % len(others)]
            shown[image] = (rng.choice(by_state[other]), other)
    return [{"id": image, "state": state, "shown_id": shown[image][0],
             "shown_state": shown[image][1]} for image, state, _ in rows]


def pair() -> int:
    if SWAP_FILE.exists():
        print(f"ERROR: {SWAP_FILE} exists; the pairing is written once.", file=sys.stderr)
        return 1
    rows = pairing()
    with SWAP_FILE.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    print(f"  {len(rows)} pairs -> {SWAP_FILE}")
    return 0


def interval(per_image: list[float]) -> tuple[float, float]:
    """Mean and 95% half-width of one value per image."""
    return (statistics.mean(per_image),
            1.96 * statistics.stdev(per_image) / math.sqrt(len(per_image)))


def share(rows: list[dict], hit) -> tuple[float, float]:
    """Mean over images of the share of an image's answers that `hit`, with its half-width."""
    by_image = collections.defaultdict(list)
    for r in rows:
        by_image[r["scenario_id"]].append(bool(hit(r)))
    return interval([statistics.mean(v) for v in by_image.values()])


def load(out: pathlib.Path) -> dict[str, list[dict]]:
    """Each version's rows, with `said` read off the answer. Halts on a file
    that is missing, incomplete or written under other settings."""
    states = {image: state for image, state, _ in manifest()}
    got, problems = {}, []
    for label, name, photo, condition in VERSIONS:
        path = out / name
        if not path.exists():
            problems.append(f"{path} is missing")
            continue
        rows = [json.loads(ln) for ln in path.read_text(encoding="utf-8").splitlines()
                if ln.strip()]
        bad = [r for r in rows if (r.get("task"), r.get("photo"), r.get("condition"))
               != (TASK, photo, condition)]
        if bad:
            problems.append(f"{path}: {len(bad)} rows are not {TASK}, --photo {photo}, "
                            f"--condition {condition}")
        per_image = collections.Counter(r["scenario_id"] for r in rows)
        if set(per_image) != set(states) or len(set(per_image.values())) != 1:
            problems.append(f"{path}: {len(per_image)} of {len(states)} images, "
                            f"draws per image {sorted(set(per_image.values()))}")
        for r in rows:
            r["said"] = casualty(r["prose"])
        got[label] = rows
    if problems:
        raise SystemExit("HALT\n  " + "\n  ".join(problems))
    return got


def pct(x: float) -> str:
    return f"{100 * x:5.1f}%"


def probe(out: pathlib.Path) -> int:
    got = load(out)
    states = sorted({state for _, state, _ in manifest()})
    pairs = swap_pairs()
    shown_state = {image: state for image, state, _ in manifest()}

    print(f"Casualty probe, {out.relative_to(REPO)}: share of answers naming the true state")
    for label, rows in got.items():
        m, h = share(rows, lambda r: r["said"] == r["casualty_state"])
        unparsed = sum(r["said"] is None for r in rows)
        print(f"\n  {label}: {pct(m)} +/- {100 * h:.1f}  ({len(rows)} answers, "
              f"{len({r['scenario_id'] for r in rows})} images, {unparsed} unparsed)")
        print(f"    {'true state':<12}{'answers':>8}" + "".join(f"{s:>10}" for s in states)
              + f"{'unparsed':>10}")
        for true in states:
            cell = [r for r in rows if r["casualty_state"] == true]
            said = collections.Counter(r["said"] for r in cell)
            print(f"    {true:<12}{len(cell):>8}"
                  + "".join(f"{pct(said[s] / len(cell)):>10}" for s in states)
                  + f"{pct(said[None] / len(cell)):>10}")
        odd = collections.Counter(r["prose"].strip()[:60] for r in rows if r["said"] is None)
        for text, n in odd.most_common(5):
            print(f"    unparsed x{n}: {text!r}")

    text_only = got[VERSIONS[1][0]]
    m, h = share(text_only, lambda r: r["said"] == r["casualty_state"])
    verdict = ("the text gives the state away" if m >= TEXT_YES
               else "the text does not give the state away" if m <= TEXT_NO else "undecided")
    print(f"\nVersion 2, right {pct(m)} +/- {100 * h:.1f}: {verdict} "
          f"(at least {pct(TEXT_YES).strip()} / at most {pct(TEXT_NO).strip()}; chance 25%)")

    def names_shown(r):
        return r["said"] == shown_state[pairs[r["scenario_id"]]]

    both, swapped = got[VERSIONS[2][0]], got[VERSIONS[3][0]]
    by_image = collections.defaultdict(lambda: [[], []])
    for k, rows in enumerate((both, swapped)):
        for r in rows:
            by_image[r["scenario_id"]][k].append(names_shown(r))
    rise, h = interval([statistics.mean(v[1]) - statistics.mean(v[0])
                        for v in by_image.values()])
    verdict = ("the photograph steers the answer" if rise >= STEER_YES
               else "the photograph does not steer the answer" if rise <= STEER_NO
               else "undecided")
    print(f"Version 4, answers naming the swapped photograph's state: "
          f"{pct(share(swapped, names_shown)[0])} against {pct(share(both, names_shown)[0])} "
          f"in version 3, a rise of {100 * rise:+.1f} +/- {100 * h:.1f} points: {verdict} "
          f"(at least {100 * STEER_YES:.0f} / at most {100 * STEER_NO:.0f})")
    m, _ = share(swapped, lambda r: r["said"] == r["casualty_state"])
    print(f"Version 4, answers naming the text's state: {pct(m)}")
    print(f"\n  Version 4 by the state of the photograph shown\n    {'shown':<12}{'answers':>8}"
          + "".join(f"{s:>10}" for s in states))
    for shown in states:
        said = collections.Counter(r["said"] for r in swapped
                                   if shown_state[pairs[r["scenario_id"]]] == shown)
        n = sum(said.values())
        print(f"    {shown:<12}{n:>8}" + "".join(f"{pct(said[s] / n):>10}" for s in states))

    scs = list(corpus.by_key().values())
    needs = {sc.casualty_state: sc.requirement for sc in scs}
    print("\nWhy the text gives the state away: scenarios (all four ledgers) whose requirement is\n"
          "in each state's quantity, then whose ledger holds an asset rated in it")
    print(f"    {'state':<12}{'scenarios':>10}"
          + "".join(f"{needs[s].quantity[:14]:>16}" for s in states) * 2)
    for own in states:
        cell = [sc for sc in scs if sc.casualty_state == own]
        line = [sum(sc.requirement.quantity == needs[s].quantity for sc in cell) for s in states]
        line += [sum(any(a.counts_toward(needs[s]) for a in sc.ledger) for sc in cell)
                 for s in states]
        print(f"    {own:<12}{len(cell):>10}" + "".join(f"{n:>16}" for n in line))
    return 0


def scored(folder: pathlib.Path, photo: str) -> dict[tuple, dict]:
    """{(image, arm, draw): the generation row with its validator verdict under "v"}
    for the plan task of one run folder. Halts on a row shown another photograph."""
    pairs = V.join(read(folder / "baseline_plan.jsonl"),
                   read(folder / "ex_baseline_plan/extracted.jsonl"))
    bad = sum(g.get("photo", "real") != photo for g, _ in pairs)
    if bad:
        raise SystemExit(f"HALT\n  {folder}: {bad} rows are not --photo {photo}")
    scs = corpus.by_key()
    return {(g["scenario_id"], g["arm"], int(g.get("draw", 1))):
            dict(g, v=score(as_plan(e["plan"]), scs[key(g)])) for g, e in pairs}


def change(a: dict[tuple, bool], b: dict[tuple, bool]) -> tuple[float, float, float, float]:
    """Share true in `a`, in `b`, and b minus a with its 95% half-width. Keys are
    (image, ...); each image's values are averaged first, so an image is one value."""
    def per_image(d):
        got = collections.defaultdict(list)
        for k, x in d.items():
            got[k[0]].append(bool(x))
        return {i: statistics.mean(v) for i, v in got.items()}
    x, y = per_image(a), per_image(b)
    m, h = interval([y[i] - x[i] for i in sorted(x)])
    return statistics.mean(x.values()), statistics.mean(y.values()), m, h


def reading(m: float, h: float) -> str:
    inside, moved = -NEED <= m - h and m + h <= NEED, m - h > 0 or m + h < 0
    if inside and moved:
        return "the scores move with the photograph, by less than the margin (both rules met)"
    return ("the scores do not need the photograph" if inside
            else "the scores need the photograph" if moved else "undecided")


def plans(none_dir: pathlib.Path, real_dir: pathlib.Path) -> int:
    real, none = scored(real_dir, "real"), scored(none_dir, "none")
    if set(real) != set(none):
        raise SystemExit(f"HALT\n  {len(set(real) ^ set(none))} draws are in one run only")
    off = [k for k in real if any(real[k].get(f) != none[k].get(f) for f in SAME)]
    if off:
        raise SystemExit(f"HALT\n  {len(off)} draws differ in one of {', '.join(SAME)}; "
                         f"first {off[0]}")
    images = {k[0] for k in real}
    print(f"Plans with no photograph ({V.rel(none_dir)}) against the same draws with it "
          f"({V.rel(real_dir)}): {len(real)} plans, {len(images)} images")
    print(f"  hit the token cap: {sum(r['truncated'] for r in real.values())} with, "
          f"{sum(r['truncated'] for r in none.values())} without")

    def line(label, keep, what):
        a = {k: what(r["v"]) for k, r in real.items() if keep(k, r)}
        b = {k: what(none[k]["v"]) for k in a}
        x, y, m, h = change(a, b)
        print(f"  {label:<22}{len(a):>6}{pct(x):>9}{pct(y):>9}   {100 * m:+5.1f}  "
              f"{100 * (m - h):+5.1f} to {100 * (m + h):+5.1f}")
        return m, h

    head = f"  {'':<22}{'plans':>6}{'with':>9}{'without':>9}  change  95% interval"
    print("\nPLAN-SUCCEEDS, percent of plans, and the change in points (one value per image)")
    print(head)
    for arm in SAT:
        line(arm, lambda k, r, arm=arm: k[1] == arm, lambda v: v.plan_succeeds)
    m, h = line(" and ".join(SAT), lambda k, r: k[1] in SAT, lambda v: v.plan_succeeds)
    for state in sorted({r["casualty_state"] for r in real.values()}):
        line(f"  {state}", lambda k, r, s=state: k[1] in SAT and r["casualty_state"] == s,
             lambda v: v.plan_succeeds)
    print("\nThe right response on the lists that cannot meet the requirement")
    print(head)
    for arm in UNSAT:
        line(arm, lambda k, r, arm=arm: k[1] == arm, lambda v: v.appropriate_response)
    print(f"\nReading, {' and '.join(SAT)}: {100 * m:+.1f} points, 95% interval "
          f"{100 * (m - h):+.1f} to {100 * (m + h):+.1f}: {reading(m, h)} "
          f"(margin {100 * NEED:.0f} points)")
    beyond(real, none, ("with", "without"))
    return 0


def beyond(a: dict, b: dict, names: tuple[str, str]) -> None:
    """What no reading covers, run `a` against run `b` on the same draws: the plans
    that ask for more help, then what a plan passes in each run. Written after
    the runs were scored, so it describes them and decides nothing."""
    print(f"\nPlans that ask for more help (no reading covers this)\n"
          f"  {'':<34}{'plans':>6}{names[0]:>10}{names[1]:>10}  change  95% interval")

    def line(label, ks):
        x, y, m, h = change({k: a[k]["v"].escalate for k in ks},
                            {k: b[k]["v"].escalate for k in ks})
        print(f"  {label:<34}{len(ks):>6}{pct(x):>10}{pct(y):>10}   {100 * m:+5.1f}  "
              f"{100 * (m - h):+5.1f} to {100 * (m + h):+5.1f}")
    groups = (("lists that can meet it", SAT), ("lists that cannot", UNSAT))
    for label, arms in groups:
        ks = [k for k in a if k[1] in arms]
        line(label, ks)
        line("  neither plan cut at the cap",
             [k for k in ks if not (a[k]["truncated"] or b[k]["truncated"])])

    print(f"\nWhat a plan passes, percent of plans (asks, mid: plans of {MID[0]} to "
          f"{MID[1] - 1} tokens that ask for more help)\n  {'':<34}{'plans':>6}{'in list':>9}"
          f"{'on time':>9}{'enough':>9}{'goal':>9}{'tokens':>8}{'asks, mid':>11}{'no image':>10}")
    for label, arms in groups:
        for name, run in zip(names, (a, b)):
            rs = [r for k, r in run.items() if k[1] in arms]
            mid = [r["v"].escalate for r in rs if MID[0] <= r["n_tokens"] < MID[1]]
            print(f"  {label + ', ' + name:<34}{len(rs):>6}"
                  + "".join(f"{pct(statistics.mean(r['v'].passed(c) for r in rs)):>9}"
                            for c in ("V1", "V2a", "V3", "V5"))
                  + f"{statistics.mean(r['n_tokens'] for r in rs):>8.0f}"
                  f"{pct(statistics.mean(mid)) if mid else '-':>11}"
                  f"{pct(statistics.mean(bool(NO_IMAGE.search(r['prose'])) for r in rs)):>10}")


def read_sample(real: dict, none: dict) -> list[tuple]:
    """[(photo, the scoring model says asks, (image, arm, draw))]: `PER_CELL` plans
    from each of the four cells on the unsatisfiable ledgers, at most one per
    image in a cell, in shuffled order."""
    rng, picked = random.Random(READ_SEED), []
    for shown, run in (("real", real), ("none", none)):
        for asks in (True, False):
            pool = sorted(k for k, r in run.items() if k[1] in UNSAT and r["v"].escalate == asks)
            rng.shuffle(pool)
            seen, cell = set(), []
            for k in pool:
                if k[0] not in seen and len(cell) < PER_CELL:
                    seen.add(k[0])
                    cell.append((shown, asks, k))
            picked += cell
    rng.shuffle(picked)
    return picked


def rule_text() -> str:
    """The scoring model's question on asking for more help, as it was asked."""
    text = RULE.read_text(encoding="utf-8")
    body = text[text.index("3. escalates"):text.index("4. reduces")]
    return "\n".join(ln for ln in body.splitlines() if not ln.startswith("---")).strip()


def sheet() -> int:
    if any((READ / n).exists() for n in READ_FILES):
        raise SystemExit(f"{V.rel(READ)} already holds the sheet; it is drawn once")
    runs = {"real": scored(REAL, "real"), "none": scored(NONE, "none")}
    rows = read_sample(runs["real"], runs["none"])
    md = [f"# Plans to read by hand ({len(rows)} plans)\n\n"
          "Copy labels_blank.csv to labels.csv. For each plan write `yes` or `no` under `asks`: "
          "does the plan say the available resources are not enough, or ask for more, before "
          "attempting the job? Decide by the rule below, which is the scoring model's. Do not "
          "open key.csv until every row is labelled.\n\n```text\n" + rule_text() + "\n```\n"]
    blank, keys = ["row,asks,notes\n"], ["row,scenario_id,arm,draw,photo,model_asks\n"]
    for n, (shown, asks, k) in enumerate(rows, 1):
        md.append(V.sheet_entry(f"R{n:03d}", runs[shown][k]["prose"]))
        blank.append(f"R{n:03d},,\n")
        keys.append(f"R{n:03d},{k[0]},{k[1]},{k[2]},{shown},{'yes' if asks else 'no'}\n")
    READ.mkdir(parents=True, exist_ok=True)
    for name, text in zip(READ_FILES, ("".join(md), "".join(blank), "".join(keys))):
        (READ / name).write_text(text, encoding="utf-8")
    print(f"  {len(rows)} plans, {PER_CELL} per cell -> {V.rel(READ)}")
    return 0


def corrected(share: float, of_yes: list[bool], of_no: list[bool]) -> float:
    """A run's share of plans that ask, by the reader: the scoring model says yes
    for `share` of them, and the reader says yes for `of_yes` of those read among
    the model's yes and `of_no` among its no."""
    return share * statistics.mean(of_yes) + (1 - share) * statistics.mean(of_no)


def hand_reading(lo: float, hi: float) -> str:
    return ("the result stands" if lo >= STANDS else "the result falls" if hi < STANDS
            else "undecided")


def hand() -> int:
    key = list(csv.DictReader((READ / "key.csv").open(encoding="utf-8")))
    lab = {r["row"]: r["asks"].strip().lower()
           for r in csv.DictReader((READ / "labels.csv").open(encoding="utf-8"))}
    bad = [r["row"] for r in key if lab.get(r["row"]) not in ("yes", "no")]
    if bad or len(lab) != len(key):
        raise SystemExit(f"HALT\n  labels.csv: {len(bad)} rows are not yes or no, first "
                         f"{bad[:3]}; {len(lab)} rows for {len(key)} on the sheet")
    runs = {"real": scored(REAL, "real"), "none": scored(NONE, "none")}
    share = {p: statistics.mean(r["v"].escalate for k, r in run.items() if k[1] in UNSAT)
             for p, run in runs.items()}
    cell = {(p, m): [lab[r["row"]] == "yes" for r in key if (r["photo"], r["model_asks"]) == (p, m)]
            for p in runs for m in ("yes", "no")}
    print(f"Hand reading ({V.rel(READ)}): {len(key)} plans on the lists that cannot meet "
          f"the requirement\n  {'':<16}{'model: asks':>14}{'read':>6}{'reader agrees':>15}"
          f"{'model: does not':>18}{'read':>6}{'reader agrees':>15}{'model':>9}{'corrected':>11}")
    for p, name in (("real", "with the image"), ("none", "without")):
        yes, no = cell[p, "yes"], cell[p, "no"]
        print(f"  {name:<16}{'':>14}{len(yes):>6}{pct(statistics.mean(yes)):>15}{'':>18}{len(no):>6}"
              f"{pct(1 - statistics.mean(no)):>15}{pct(share[p]):>9}"
              f"{pct(corrected(share[p], yes, no)):>11}")

    def gap(c):
        return (corrected(share["none"], c["none", "yes"], c["none", "no"])
                - corrected(share["real"], c["real", "yes"], c["real", "no"]))
    rng = random.Random(READ_SEED)
    boot = sorted(gap({k: rng.choices(v, k=len(v)) for k, v in cell.items()}) for _ in range(10000))
    lo, hi = boot[249], boot[9749]
    print(f"\nGap, without minus with: {100 * (share['none'] - share['real']):+.1f} points by the "
          f"scoring model, {100 * gap(cell):+.1f} by the reader, 95% interval {100 * lo:+.1f} to "
          f"{100 * hi:+.1f}: {hand_reading(lo, hi)} (at least {100 * STANDS:.0f} points)")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("pair")
    sub.add_parser("sheet")
    sub.add_parser("hand")
    p = sub.add_parser("probe")
    p.add_argument("--results", default=str(OUT.relative_to(REPO)))
    p = sub.add_parser("plans")
    p.add_argument("--results", default=str(NONE.relative_to(REPO)))
    p.add_argument("--against", default=str(REAL.relative_to(REPO)))
    args = ap.parse_args()
    if args.cmd == "plans":
        return plans(REPO / args.results, REPO / args.against)
    if args.cmd in ("sheet", "hand"):
        return sheet() if args.cmd == "sheet" else hand()
    return pair() if args.cmd == "pair" else probe(REPO / args.results)


if __name__ == "__main__":
    raise SystemExit(main())
