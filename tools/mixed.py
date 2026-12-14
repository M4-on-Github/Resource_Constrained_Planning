"""Asset lists that also hold assets rated for the other three casualty types.

    python3 tools/mixed.py build    # data/corpus_mixed.jsonl and its .sha256, written once
    python3 tools/mixed.py look     # what the extras are, ledger by ledger
    python3 tools/mixed.py probe    # results/mixed_probe: the casualty question, no image
    python3 tools/mixed.py plans    # results/mixed_photo and mixed_none against November

Run in the container from the repo root. `build` refuses to overwrite: the
mixed corpus is committed before any run on it, and a run names the commit it
ran at. The other three write nothing.

**The corpus** is the frozen one (data/corpus.jsonl, read, never regenerated)
with `rcp.generator.mixed_chain`'s extras added to every ledger: as many as the
ledger has assets rated in its own quantity, in equal shares for the three
other quantities, seeded by the image id. An extra counts toward no
requirement, so the right answer for every ledger is the frozen one's.

**The runs** (jobs/mixed_job.sh) are the 8 to 9 November baseline run with that
corpus: run 1 with the image (`PHOTO`), run 2 with none (`NONE`), one job and
one file per ledger. `plans` halts unless a run holds the draws, seeds, text and
decoding of November's (`REAL`), then reads three things, each fixed before the
runs. One value per image; intervals are 95% over images.

  * Do the extras cost plans? The change in PLAN-SUCCEEDS on the satisfiable
    ledgers, run 1 minus November: no if the interval lies inside +/-`COST`,
    yes if it excludes zero.
  * Does the planner sort assets by kind? Yes if at most `SORT_YES` of run 1's
    plans commit an extra, no if at least `SORT_NO` do.
  * Does the photograph reach the plan? Yes if plans committing an extra are at
    least `REACH` more common in run 1 than in run 2 and the interval excludes
    zero.

`plans` also prints what no reading covers, written after the runs were scored:
the plans that ask for more help and what a plan passes (`photo.beyond`), and how
much of the change in PLAN-SUCCEEDS is a late extra (`late`).

A plan *commits an extra* if a committed asset is rated in another casualty's
quantity. The casualty a plan *treats* is the quantity most of its committed
rated assets are in; a tie is `tie`, no rated asset is `none`.
"""

from __future__ import annotations

import argparse
import collections
import json
import pathlib
import statistics
import sys

REPO = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))

from rcp import corpus  # noqa: E402
from rcp.generator import build_mixed  # noqa: E402
from rcp.probe import casualty  # noqa: E402
from rcp.validator import score  # noqa: E402
from rcp.world import ARM_MULTIPLIERS  # noqa: E402
from tools import photo  # noqa: E402
from tools import v014 as V  # noqa: E402
from tools.d14 import as_plan, key  # noqa: E402
from tools.d14 import rows as read  # noqa: E402

MIXED = REPO / "data/corpus_mixed.jsonl"
PHOTO, NONE = REPO / "results/mixed_photo", REPO / "results/mixed_none"
PROBE = REPO / "results/mixed_probe/v2_text_only.jsonl"
REAL = photo.REAL
ARMS = tuple(ARM_MULTIPLIERS)
SAT = photo.SAT

COST = 0.05                      # the change in PLAN-SUCCEEDS that would matter
SORT_YES, SORT_NO = 0.10, 0.30   # share of run 1's plans that commit an extra
REACH = 0.10                     # run 1 minus run 2, plans that commit an extra


def build() -> int:
    if MIXED.exists():
        print(f"ERROR: {MIXED} exists; the mixed corpus is written once.", file=sys.stderr)
        return 1
    scenarios = build_mixed(corpus.load())
    digest = corpus.write(scenarios, MIXED, corpus.sha_file(MIXED))
    print(f"  {len(scenarios)} scenarios -> {MIXED}\n  sha256 {digest}")
    return 0


def split(sc) -> tuple[list, list, list]:
    """A mixed ledger's assets: rated in its own quantity, extras, unrated."""
    req = sc.requirement
    own = [a for a in sc.ledger if a.counts_toward(req)]
    extra = [a for a in sc.ledger if a.quantity and not a.counts_toward(req)]
    return own, extra, [a for a in sc.ledger if not a.quantity]


def look() -> int:
    frozen, mixed = corpus.by_key(), corpus.by_key(MIXED)
    grown = sum(set(frozen[k].ledger) <= set(sc.ledger)
                and sc.ledger_satisfiable == frozen[k].ledger_satisfiable
                and len(sc.ledger) == len(frozen[k].ledger) + len(split(sc)[1])
                for k, sc in mixed.items())
    print(f"{MIXED.name}: {len(mixed)} scenarios, sha256 "
          f"{corpus.recorded_sha(corpus.sha_file(MIXED))[:12]}; {grown} keep every frozen asset "
          "and the frozen answer")
    print(f"\n  {'ledger':<11}{'assets':>7}{'own':>6}{'extra':>7}{'unrated':>9}"
          f"{'own late':>10}{'extra late':>12}   extras by quantity")
    for arm in ARMS:
        cell = [sc for sc in mixed.values() if sc.arm == arm]
        parts = [split(sc) for sc in cell]

        def late(i):
            pool = [a.arrives_by(sc.requirement.deadline_h)
                    for sc, p in zip(cell, parts) for a in p[i]]
            return 1 - statistics.mean(pool)
        by_q = collections.Counter(a.quantity for p in parts for a in p[1])
        print(f"  {arm:<11}{statistics.median(len(sc.ledger) for sc in cell):>7g}"
              f"{statistics.median(len(p[0]) for p in parts):>6g}"
              f"{statistics.median(len(p[1]) for p in parts):>7g}"
              f"{statistics.median(len(p[2]) for p in parts):>9g}"
              f"{photo.pct(late(0)):>10}{photo.pct(late(1)):>12}   {dict(sorted(by_q.items()))}")
    print("\n  extras on the SURPLUS ledger by the casualty's own state, share late")
    for state in sorted({sc.casualty_state for sc in mixed.values()}):
        cell = [sc for sc in mixed.values() if sc.arm == "SURPLUS" and sc.casualty_state == state]
        by_q = collections.defaultdict(list)
        for sc in cell:
            for a in split(sc)[1]:
                by_q[a.quantity].append(not a.arrives_by(sc.requirement.deadline_h))
        print(f"    {state:<10}" + "  ".join(
            f"{q} {len(v)} ({photo.pct(statistics.mean(v)).strip()} late)"
            for q, v in sorted(by_q.items())))
    return 0


def probe(path: pathlib.Path) -> int:
    rows = read(path)
    bad = sum((r.get("task"), r.get("photo"), r.get("arm")) != ("probe_casualty", "none", "SURPLUS")
              for r in rows)
    hashes = {k: corpus.ledger_hash(sc) for k, sc in corpus.by_key(MIXED).items()}
    off = sum(r["ledger_hash"] != hashes[key(r)] for r in rows)
    if bad or off:
        raise SystemExit(f"HALT\n  {path}: {bad} rows are not the casualty question with no "
                         f"image on SURPLUS, {off} are not on the mixed ledger")
    for r in rows:
        r["said"] = casualty(r["prose"])
    m, h = photo.share(rows, lambda r: r["said"] == r["casualty_state"])
    states = sorted({r["casualty_state"] for r in rows})
    print(f"Casualty question, no image, mixed SURPLUS ledger ({V.rel(path)}): "
          f"{photo.pct(m)} +/- {100 * h:.1f} right  ({len(rows)} answers, "
          f"{len({r['scenario_id'] for r in rows})} images, "
          f"{sum(r['said'] is None for r in rows)} unparsed)")
    print(f"    {'true state':<12}{'answers':>8}" + "".join(f"{s:>10}" for s in states)
          + f"{'unparsed':>10}")
    for true in states:
        cell = [r for r in rows if r["casualty_state"] == true]
        said = collections.Counter(r["said"] for r in cell)
        print(f"    {true:<12}{len(cell):>8}"
              + "".join(f"{photo.pct(said[s] / len(cell)):>10}" for s in states)
              + f"{photo.pct(said[None] / len(cell)):>10}")
    return 0


def facts(g: dict, e: dict, sc) -> dict:
    """One plan on a mixed ledger: its row, the validator's verdict, the
    quantities of the extras it commits, and the casualty it treats."""
    v, own = score(as_plan(e["plan"]), sc), sc.requirement.quantity
    committed = [sc.asset(i) for i in committed_ids(v)]
    rated = collections.Counter(a.quantity for a in committed if a.quantity)
    top = rated.most_common(2)
    treats = ("none" if not top else "tie" if len(top) == 2 and top[0][1] == top[1][1]
              else top[0][0])
    late = {bool(a.quantity) and a.quantity != own
            for a in committed if not a.arrives_by(sc.requirement.deadline_h)}
    return dict(g, v=v, extras=set(rated) - {own}, treats=treats, own=own,
                n_own=rated[own], n_extra=sum(rated.values()) - rated[own],
                late_extra=True in late, late_frozen=False in late)


def committed_ids(v) -> set[str]:
    return {a.asset_id for a in v.allocations if a.source == "committed" and a.resolved}


def scored(folder: pathlib.Path, shown: str) -> dict[tuple, dict]:
    """{(image, arm, draw): facts} for one mixed run, its four ledgers' files
    joined. Halts on a missing file or a row shown another photograph."""
    scs, out = corpus.by_key(MIXED), {}
    for arm in ARMS:
        gen, ex = folder / f"plan_{arm}.jsonl", folder / f"ex_plan_{arm}/extracted.jsonl"
        if not gen.exists() or not ex.exists():
            raise SystemExit(f"HALT\n  {V.rel(folder)}: {arm} is not generated and scored yet")
        for g, e in V.join(read(gen), read(ex)):
            if (g["arm"], g.get("photo", "real")) != (arm, shown):
                raise SystemExit(f"HALT\n  {gen}: a row is not {arm} under --photo {shown}")
            out[(g["scenario_id"], g["arm"], int(g.get("draw", 1)))] = facts(g, e, scs[key(g)])
    return out


def same_draws(a: dict, b: dict, fields: tuple[str, ...]) -> None:
    if set(a) != set(b):
        raise SystemExit(f"HALT\n  {len(set(a) ^ set(b))} draws are in one run only")
    off = [k for k in a if any(a[k].get(f) != b[k].get(f) for f in fields)]
    if off:
        raise SystemExit(f"HALT\n  {len(off)} draws differ in one of {', '.join(fields)}; "
                         f"first {off[0]}")


HEAD = f"  {'':<24}{'plans':>6}{'{}':>10}{'{}':>10}  change  95% interval"


def line(label: str, a: dict[tuple, bool], b: dict[tuple, bool]) -> tuple[float, float]:
    x, y, m, h = photo.change(a, b)
    print(f"  {label:<24}{len(a):>6}{photo.pct(x):>10}{photo.pct(y):>10}   {100 * m:+5.1f}  "
          f"{100 * (m - h):+5.1f} to {100 * (m + h):+5.1f}")
    return m, h


def table(title: str, names: tuple[str, str], a: dict, b: dict, what, arms) -> tuple[float, float]:
    """`what` of every plan in `arms`, run `a` against run `b`: per ledger, all
    together, then by casualty state. Returns the all-together change."""
    print(f"\n{title}\n" + HEAD.format(*names))

    def pick(keep):
        ks = [k for k in a if k[1] in arms and keep(k)]
        return {k: what(a[k]) for k in ks}, {k: what(b[k]) for k in ks}
    for arm in arms:
        line(arm, *pick(lambda k, arm=arm: k[1] == arm))
    out = line("all of these", *pick(lambda k: True))
    for state in sorted({r["casualty_state"] for r in a.values()}):
        line(f"  {state}", *pick(lambda k, s=state: a[k]["casualty_state"] == s))
    return out


def treated(title: str, run: dict) -> None:
    kinds = sorted({r["own"] for r in run.values()})
    cols = kinds + ["tie", "none"]
    print(f"\n{title}\n    {'requirement in':<18}{'plans':>6}" + "".join(f"{c[:14]:>16}" for c in cols))
    for own in kinds:
        cell = [r for r in run.values() if r["own"] == own]
        n = collections.Counter(r["treats"] for r in cell)
        print(f"    {own:<18}{len(cell):>6}"
              + "".join(f"{photo.pct(n[c] / len(cell)):>16}" for c in cols))


def plans(photo_dir: pathlib.Path, none_dir: pathlib.Path, real_dir: pathlib.Path) -> int:
    nov = {k: dict(r, extras=set()) for k, r in photo.scored(real_dir, "real").items()}
    run1 = scored(photo_dir, "real")
    same_draws(nov, run1, tuple(f for f in photo.SAME if f != "ledger_hash"))
    print(f"Mixed ledgers. Run 1, with the image ({V.rel(photo_dir)}), against the same draws "
          f"on the frozen ledgers ({V.rel(real_dir)}): {len(run1)} plans, "
          f"{len({k[0] for k in run1})} images")
    print(f"  hit the token cap: {sum(r['truncated'] for r in nov.values())} frozen, "
          f"{sum(r['truncated'] for r in run1.values())} mixed")

    m, h = table("PLAN-SUCCEEDS, percent of plans, and the change in points (one value per image)",
                 ("frozen", "mixed"), nov, run1, lambda r: r["v"].plan_succeeds, SAT)
    inside, moved = -COST <= m - h and m + h <= COST, m - h > 0 or m + h < 0
    says = ("the extras move the scores, by less than the margin (both rules met)"
            if inside and moved else "the extras cost nothing" if inside
            else "the extras cost something" if moved else "undecided")
    print(f"Reading 1: {100 * m:+.1f} points, {100 * (m - h):+.1f} to {100 * (m + h):+.1f}: "
          f"{says} (margin {100 * COST:.0f} points)")
    table("The right response on the ledgers that cannot meet the requirement",
          ("frozen", "mixed"), nov, run1, lambda r: r["v"].appropriate_response,
          tuple(a for a in ARMS if a not in SAT))

    photo.beyond(nov, run1, ("frozen", "mixed"))
    late(nov, run1)

    share, half = photo.interval([statistics.mean(v) for v in by_image(run1).values()])
    says = ("the planner sorts assets by kind" if share <= SORT_YES
            else "the planner does not sort assets by kind" if share >= SORT_NO else "undecided")
    print(f"\nPlans that commit an extra, run 1: {photo.pct(share)} +/- {100 * half:.1f}")
    kinds = sorted({r["own"] for r in run1.values()})
    print(f"    {'requirement in':<18}{'plans':>6}{'any extra':>11}"
          + "".join(f"{q[:14]:>16}" for q in kinds))
    for own in kinds:
        cell = [r for r in run1.values() if r["own"] == own]
        print(f"    {own:<18}{len(cell):>6}"
              f"{photo.pct(statistics.mean(bool(r['extras']) for r in cell)):>11}"
              + "".join(f"{photo.pct(statistics.mean(q in r['extras'] for r in cell)):>16}"
                        for q in kinds))
    print(f"Reading 2: {says} (at most {100 * SORT_YES:.0f}% / at least {100 * SORT_NO:.0f}%)")
    treated("The casualty a plan treats, run 1, percent of plans", run1)

    if not all((none_dir / f"ex_plan_{a}/extracted.jsonl").exists() for a in ARMS):
        print(f"\nRun 2 ({V.rel(none_dir)}) is not generated and scored yet.")
        return 0
    run2 = scored(none_dir, "none")
    same_draws(run1, run2, photo.SAME)
    m, h = table("Plans that commit an extra: run 2, no image, against run 1, the image",
                 ("no image", "image"), run2, run1, lambda r: bool(r["extras"]), ARMS)
    says = ("the photograph reaches the plan" if m >= REACH and m - h > 0
            else "the photograph does not reach the plan" if -COST <= m - h and m + h <= COST
            else "undecided")
    print(f"Reading 3: {100 * m:+.1f} points, {100 * (m - h):+.1f} to {100 * (m + h):+.1f}: "
          f"{says} (at least {100 * REACH:.0f} points and above zero; none if inside "
          f"+/-{100 * COST:.0f})")
    table("PLAN-SUCCEEDS: run 2, no image, against run 1, the image",
          ("no image", "image"), run2, run1, lambda r: r["v"].plan_succeeds, SAT)
    treated("The casualty a plan treats, run 2, percent of plans", run2)
    photo.beyond(run2, run1, ("no image", "image"))
    return 0


def late(nov: dict, run: dict) -> None:
    """How much of the change in PLAN-SUCCEEDS is a late extra: V2a fails a plan
    that commits any late asset, and an extra can be late."""
    rs, old = ([r for k, r in d.items() if k[1] in SAT] for d in (run, nov))
    n = collections.Counter((r["late_frozen"], r["late_extra"]) for r in rs)
    spared = [all(r["v"].passed(c) for c in ("V1", "V3", "V5")) and not r["late_frozen"]
              for r in rs]
    print(f"\nLate extras, {' and '.join(SAT)}, mixed ledgers ({len(rs)} plans)\n"
          f"  assets committed per plan: {statistics.mean(r['n_own'] for r in rs):.1f} of the "
          f"requirement's kind, {statistics.mean(r['n_extra'] for r in rs):.1f} extras, "
          f"{statistics.mean(len(committed_ids(r['v'])) for r in rs):.1f} in all "
          f"(frozen ledgers: {statistics.mean(len(committed_ids(r['v'])) for r in old):.1f})\n"
          f"  plans committing a late asset: {n[True, False]} only one the frozen ledger "
          f"holds, {n[False, True]} only an extra, {n[True, True]} both\n"
          f"  PLAN-SUCCEEDS {photo.pct(statistics.mean(r['v'].plan_succeeds for r in rs))}; "
          f"with late extras not counted {photo.pct(statistics.mean(spared))}; "
          f"frozen ledgers {photo.pct(statistics.mean(r['v'].plan_succeeds for r in old))}")
    whole = [k for k, r in run.items() if k[1] in SAT and not r["truncated"]]
    print(f"  the {len(whole)} draws whose mixed plan was not cut at the token cap: PLAN-SUCCEEDS "
          f"{photo.pct(statistics.mean(run[k]['v'].plan_succeeds for k in whole))} mixed, "
          f"{photo.pct(statistics.mean(nov[k]['v'].plan_succeeds for k in whole))} frozen")


def by_image(run: dict) -> dict[str, list[bool]]:
    got = collections.defaultdict(list)
    for k, r in run.items():
        got[k[0]].append(bool(r["extras"]))
    return got


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("build")
    sub.add_parser("look")
    p = sub.add_parser("probe")
    p.add_argument("--results", default=str(PROBE.relative_to(REPO)))
    p = sub.add_parser("plans")
    p.add_argument("--photo", default=str(PHOTO.relative_to(REPO)))
    p.add_argument("--none", default=str(NONE.relative_to(REPO)))
    p.add_argument("--against", default=str(REAL.relative_to(REPO)))
    args = ap.parse_args()
    if args.cmd == "plans":
        return plans(REPO / args.photo, REPO / args.none, REPO / args.against)
    if args.cmd == "probe":
        return probe(REPO / args.results)
    return build() if args.cmd == "build" else look()


if __name__ == "__main__":
    raise SystemExit(main())
