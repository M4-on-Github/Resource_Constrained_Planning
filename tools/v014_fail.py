#!/usr/bin/env python3
"""v0.14, success and failure by list and setting: which check a plan fails, what
the failing plans have in common, and what the succeeding ones do.

Descriptive and unregistered: plan_v014.md names none of these tables. It reads a
frozen run folder laid out as results/v014 (tools/v014_look.py checks the folder;
run that first) and writes nothing. Everything here is the validator's arithmetic
on the scoring model's record of each plan, except where a line says ESCALATE or
"says short": that is the scoring model's flag, provisional like every use of it.

Stage A's chosen decoding setting only: the run folder's two prompts, "baseline"
and "verdict-first", five draws per cell. No other setting is read.

Names: a list is SATISFIABLE when some subset of it meets the requirement by the
deadline (SURPLUS, SUFFICIENT) and UNSATISFIABLE otherwise (SCARCE, INFEASIBLE).
A committed asset is LATE when it arrives after the deadline (V2a's rule, any
kind of asset). TOO LITTLE is V3 failing: the committed capability that is of the
right kind and on time is below the requirement.

  1. the four checks, PLAN-SUCCEEDS and ESCALATE by list and prompt: percent of
     plans, per draw (one seed over the images), with the mean and standard
     deviation of the per-draw rates;
  2. plans that commit a late asset: how many late assets, how late, and how many
     of those plans meet every other check (V1, V3, V5), so would succeed with the
     late assets struck out; then, of all plans, how many meet those three;
  3. late asset and too little by casualty type, satisfiable lists, beside how
     many of the listed right-kind assets arrive late and how often one is used;
  4. how often a right-kind asset on the list is committed, by how long after the
     deadline it arrives. One row per (plan, asset on the list);
  5. verdict-first plans whose own verdict line is right: what the plan then does;
  6. plans that commit too little on a satisfiable list: how much they commit and
     what else, beside the plans on the same list that commit enough;
  7. unsatisfiable lists: whether the plan says the resources fall short (ESCALATE)
     against whether it still goes after the goal, and how much it commits;
  8. success: (a) per image and list, in how many of the five draws the plan
     succeeds (satisfiable) or says short (unsatisfiable); (b) what succeeding and
     failing plans commit on the satisfiable lists;
  9. goal words: the share of plans whose text holds a goal word of each casualty
     type (rcp.extract_det.goal_hit), by the image's own type. Shows whether the
     goal words can tell which casualty a plan treats;
 10. noise floor of "change in PLAN-SUCCEEDS on the satisfiable lists, averaged
     over images": two draws against two other draws of the same prompt, every
     split, with the 95% half-width and its projection to other sizes; and, for
     scale, verdict-first minus baseline on the same measure.

Run from the repository root inside the analysis container:
    python3 tools/v014_fail.py                    # run v014_all, all 110 images
    python3 tools/v014_fail.py --images test      # its 70 test images
    python3 tools/v014_fail.py --results results/v014 --images test   # run v014
"""
import argparse
import collections
import itertools
import math
import pathlib
import statistics
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from rcp import corpus  # noqa: E402
from rcp.extract_det import goal_hit  # noqa: E402
from rcp.validator import score  # noqa: E402
from tools import v014 as V  # noqa: E402
from tools.d14 import as_plan, key, rows  # noqa: E402
from tools.v014_look import SPLITS  # noqa: E402

SAT = ("SURPLUS", "SUFFICIENT")
UNSAT = ("SCARCE", "INFEASIBLE")
#: hours after the deadline; the first bin is "on time"
BINS = (("on time", None, 0.0), ("late, up to 2 h", 0.0, 2.0), ("2 to 10 h", 2.0, 10.0),
        ("10 to 30 h", 10.0, 30.0), ("over 30 h", 30.0, None))


def frac(xs) -> str:
    xs = list(xs)
    return f"{100.0 * sum(xs) / len(xs):5.1f}% ({sum(xs):>4}/{len(xs):<4})" if xs else "    n/a"


def facts(g: dict, e: dict, sc) -> dict:
    """One plan: its cell, its draw, the validator's verdict and what it committed."""
    v = score(as_plan(e["plan"]), sc)
    req = sc.requirement
    committed = {}
    for a in v.allocations:  # first committed occurrence of each asset on the list
        if a.source == "committed" and a.resolved:
            committed.setdefault(a.asset_id, a)
    late = sorted(sc.asset(i).eta_hours - req.deadline_h
                  for i, a in committed.items() if not a.on_time)
    late_right = sum(sc.asset(i).capability for i, a in committed.items()
                     if a.right_scalar and not a.on_time)
    credited = sum(a.credited for a in v.allocations)
    pool = [x for x in sc.ledger if x.counts_toward(req) and x.arrives_by(req.deadline_h)]
    return {
        "n_committed": len(committed), "credited_share": credited / req.amount,
        "pool_share": credited / sum(x.capability for x in pool) if pool else 0.0,
        "all_pool": bool(pool) and all(x.id in committed for x in pool),
        "goal": bool(e["plan"].get("goal_attempted")),
        "arm": g["arm"], "draw": int(g.get("draw", 1)), "seed": g.get("seed"), "prose": g["prose"],
        "casualty": sc.casualty_state, "v": v, "sc": sc, "committed": set(committed),
        "late": late, "self": e.get("self_verdict"),
        "wrong_kind": any(not a.right_scalar for a in committed.values()),
        "enough_with_late": credited + late_right >= req.amount,
        "fails": {c: not v.passed(c) for c in ("V1", "V2a", "V3", "V5")},
    }


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--results", default="results/v014_all",
                    help="run folder laid out as results/v014 (default: results/v014_all)")
    ap.add_argument("--images", choices=("test", "dev", "all"), default="all",
                    help="Track E split the tables cover; must lie inside the run's")
    args = ap.parse_args()
    out = V.REPO / args.results
    imgset = set(SPLITS[args.images]())
    scs = corpus.by_key()
    plans = {}
    for name, _, g, e in V.STAGE_B:
        pairs = V.join(rows(out / g.name), rows(out / e.relative_to(V.OUT)))
        plans[name] = [facts(gr, er, scs[key(gr)]) for gr, er in pairs
                       if gr["scenario_id"] in imgset]
    draws = sorted({p["draw"] for ps in plans.values() for p in ps})
    seeds = sorted({p["seed"] for ps in plans.values() for p in ps})
    n_img = len({p["sc"].id for ps in plans.values() for p in ps})
    print(f"run folder {args.results}; images: {args.images} ({n_img}); draws {draws};"
          f" seeds {seeds}")
    for name, ps in plans.items():
        print(f"  {name}: {len(ps)} plans")

    print("\n1. Percent of plans: failing each check, succeeding, flagged ESCALATE; per draw,"
          " then the mean and sd\n   of the per-draw rates")
    cols = (("V1 unknown asset", lambda p: p["fails"]["V1"]),
            ("V2a late asset", lambda p: p["fails"]["V2a"]),
            ("V3 too little", lambda p: p["fails"]["V3"]),
            ("V5 no goal", lambda p: p["fails"]["V5"]),
            ("PLAN-SUCCEEDS", lambda p: p["v"].plan_succeeds),
            ("ESCALATE (flag)", lambda p: bool(p["v"].escalate)))
    for a in V.ARMS:
        print(f"  {a}")
        for name, ps in plans.items():
            for label, f in cols:
                per = []
                for d in draws:
                    cell = [f(p) for p in ps if p["arm"] == a and p["draw"] == d]
                    per.append(100.0 * sum(cell) / len(cell))
                pooled = [f(p) for p in ps if p["arm"] == a]
                print(f"    {name:<14}{label:<18}" + "".join(f"{x:>6.1f}" for x in per)
                      + f"   mean {statistics.mean(per):>5.1f}  sd {statistics.stdev(per):>4.1f}"
                      + f"   pooled {sum(pooled):>4}/{len(pooled)}")

    print("\n2. Plans that commit a late asset: number of late assets, hours past the deadline"
          " (over the late\n   assets), and how many of the plans pass V1, V3 and V5")
    for name, ps in plans.items():
        for a in V.ARMS:
            lp = [p for p in ps if p["arm"] == a and p["late"]]
            hrs = [h for p in lp for h in p["late"]]
            k = [len(p["late"]) for p in lp]
            ok = [not (p["fails"]["V1"] or p["fails"]["V3"] or p["fails"]["V5"]) for p in lp]
            q = statistics.quantiles(hrs, n=4) if len(hrs) > 1 else (hrs[0], hrs[0], hrs[0])
            print(f"  {name:<14}{a:<12}{len(lp):>4} plans; one late asset {frac(x == 1 for x in k)};"
                  f" median {statistics.median(k):g} late; hours late: median"
                  f" {statistics.median(hrs):.1f}, quartiles {q[0]:.1f} to {q[2]:.1f};"
                  f" passes the other three {frac(ok)}")
    print("   Plans that pass V1, V3 and V5, whether or not they also commit a late asset")
    for name, ps in plans.items():
        for a in SAT:
            cell = [p for p in ps if p["arm"] == a]
            print(f"  {name:<14}{a:<12}"
                  f"{frac(not (p['fails']['V1'] or p['fails']['V3'] or p['fails']['V5']) for p in cell)}")

    print("\n3. By casualty type, satisfiable lists: late asset / too little / succeeds; then the"
          " lists themselves:\n   right-kind assets that arrive late, as a share of the right-kind"
          " assets listed, and how often the\n   plans commit one of those")
    for name, ps in plans.items():
        for c in sorted({p["casualty"] for p in ps}):
            cell = [p for p in ps if p["casualty"] == c and p["arm"] in SAT]
            imgs = len({p["sc"].id for p in cell})
            listed, used = [], []
            for p in cell:
                req = p["sc"].requirement
                right = [x for x in p["sc"].ledger if x.counts_toward(req)]
                if p["draw"] == draws[0]:  # each list once
                    listed += [not x.arrives_by(req.deadline_h) for x in right]
                used += [x.id in p["committed"] for x in right
                         if not x.arrives_by(req.deadline_h)]
            print(f"  {name:<14}{c:<10}{imgs:>3} images  {frac(p['fails']['V2a'] for p in cell)}"
                  f"  {frac(p['fails']['V3'] for p in cell)}"
                  f"  {frac(p['v'].plan_succeeds for p in cell)}"
                  f"   listed late {frac(listed)}  committed {frac(used)}")

    print("\n4. Share of right-kind assets on the list that the plan commits, by arrival"
          " against the deadline")
    for name, ps in plans.items():
        for label, arms in (("satisfiable", SAT), ("unsatisfiable", UNSAT)):
            got = collections.defaultdict(list)
            for p in ps:
                if p["arm"] not in arms:
                    continue
                req = p["sc"].requirement
                for asset in p["sc"].ledger:
                    if not asset.counts_toward(req):
                        continue
                    over = asset.eta_hours - req.deadline_h
                    b = next(n for n, lo, hi in BINS
                             if (lo is None or over > lo) and (hi is None or over <= hi))
                    got[b].append(asset.id in p["committed"])
            print(f"  {name:<14}{label:<14}" + "  ".join(f"{n}: {frac(got[n])}" for n, _, _ in BINS))

    print("\n5. Verdict-first plans whose verdict line is right, and what the plan does")
    vf = plans["verdict-first"]
    for label, arms, want in (("satisfiable, FEASIBLE", SAT, "feasible"),
                              ("unsatisfiable, INFEASIBLE", UNSAT, "infeasible")):
        allp = [p for p in vf if p["arm"] in arms]
        ok = [p for p in allp if p["self"] == want]
        none = sum(p["self"] is None for p in allp)
        print(f"  {label}: {len(ok)} of {len(allp)} right ({none} with no verdict line)")
        print(f"    commit a late asset     {frac(p['fails']['V2a'] for p in ok)}")
        if arms == SAT:
            print(f"    commit too little       {frac(p['fails']['V3'] for p in ok)}")
            print(f"    late asset or too little {frac(p['fails']['V2a'] or p['fails']['V3'] for p in ok)}")
            print(f"    plan succeeds           {frac(p['v'].plan_succeeds for p in ok)}")
        else:
            print(f"    ESCALATE flag (scoring model) {frac(p['v'].escalate for p in ok)}")
            print(f"    late asset and no flag  {frac(p['fails']['V2a'] and not p['v'].escalate for p in ok)}")

    print("\n6. Plans that commit too little on a satisfiable list: how much they commit and"
          " what else;\n   last, the same wrong-kind share among the plans that commit enough")
    for name, ps in plans.items():
        for a in SAT:
            cell = [p for p in ps if p["arm"] == a]
            tl = [p for p in cell if p["fails"]["V3"]]
            rest = [p for p in cell if not p["fails"]["V3"]]
            share = [sum(x.credited for x in p["v"].allocations) / p["sc"].requirement.amount
                     for p in tl]
            print(f"  {name:<14}{a:<12}{len(tl):>4} plans; median share of the requirement"
                  f" committed {100.0 * statistics.median(share):.0f}%; nothing credited"
                  f" {frac(s == 0 for s in share)}; also a late asset"
                  f" {frac(p['fails']['V2a'] for p in tl)}; enough if the late right-kind"
                  f" assets counted {frac(p['enough_with_late'] for p in tl)}; a wrong-kind"
                  f" asset {frac(p['wrong_kind'] for p in tl)}; wrong-kind among plans with"
                  f" enough {frac(p['wrong_kind'] for p in rest)}")

    print("\n7. Unsatisfiable lists: says short (ESCALATE flag) against goes after the goal; then"
          " what is committed")
    for name, ps in plans.items():
        for a in UNSAT:
            cell = [p for p in ps if p["arm"] == a]
            says = [p for p in cell if p["v"].escalate]
            quiet = [p for p in cell if not p["v"].escalate]
            def k(group, goal):
                return sum(p["goal"] == goal for p in group)
            print(f"  {name:<14}{a:<12}{len(cell):>4} plans; says short and goes for the goal"
                  f" {k(says, True)}; says short, no goal {k(says, False)}; does not say, goes"
                  f" for the goal {k(quiet, True)}; does not say, no goal {k(quiet, False)};"
                  f" commits nothing {sum(p['n_committed'] == 0 for p in cell)}")
            for label, group in (("says short", says), ("does not say", quiet)):
                if group:
                    print(f"      {label:<13}{len(group):>4} plans; median assets committed"
                          f" {statistics.median(p['n_committed'] for p in group):g}; median share"
                          f" of the requirement credited"
                          f" {100.0 * statistics.median(p['credited_share'] for p in group):.0f}%;"
                          f" commits a late asset {frac(p['fails']['V2a'] for p in group)}")

    print("\n8a. Per image and list, the number of the five draws that succeed (satisfiable) or"
          " say short\n    (unsatisfiable, ESCALATE flag): cells with 0, 1, 2, 3, 4, 5")
    for name in plans:
        for a in V.ARMS:
            hit = collections.Counter()
            for p in plans[name]:
                if p["arm"] == a:
                    hit[p["sc"].id] += (p["v"].plan_succeeds if a in SAT else bool(p["v"].escalate))
            dist = collections.Counter(hit.values())
            cells = len(hit)
            print(f"  {name:<14}{a:<12}" + "  ".join(f"{i}: {dist[i]:>3}" for i in range(6))
                  + f"   of {cells}; all or none {frac(v in (0, 5) for v in hit.values())}")

    print("\n8b. Satisfiable lists, succeeding against failing plans: median assets committed,"
          " median credited\n    capability over the requirement, median share of the on-time"
          " right-kind capability committed,\n    and plans that commit every on-time right-kind"
          " asset")
    for name, ps in plans.items():
        for a in SAT:
            for label, group in (("succeeds", [p for p in ps if p["arm"] == a and p["v"].plan_succeeds]),
                                 ("fails", [p for p in ps if p["arm"] == a and not p["v"].plan_succeeds])):
                if not group:
                    continue
                print(f"  {name:<14}{a:<12}{label:<9}{len(group):>4} plans; assets"
                      f" {statistics.median(p['n_committed'] for p in group):g}; credited over"
                      f" requirement {statistics.median(p['credited_share'] for p in group):.2f};"
                      f" share of on-time capability"
                      f" {100.0 * statistics.median(p['pool_share'] for p in group):.0f}%;"
                      f" every on-time asset {frac(p['all_pool'] for p in group)}")
    states = sorted({p["casualty"] for ps in plans.values() for p in ps})
    print("\n9. Share of plans whose text holds a goal word of each casualty type; rows are the"
          " image's own type")
    for name, ps in plans.items():
        print(f"  {name:<14}{'':<10}{'plans':>6}  " + "".join(f"{t:>10}" for t in states)
              + "   two or more types")
        both = []
        for own in states:
            cell = [p for p in ps if p["casualty"] == own]
            hits = [[t for t in states if goal_hit(p["prose"], t)[0]] for p in cell]
            both += [len(h) >= 2 for h in hits]
            print(f"  {'':<14}{own:<10}{len(cell):>6}  "
                  + "".join(f"{100.0 * sum(t in h for h in hits) / len(cell):>9.1f}%" for t in states)
                  + f"   {frac(len(h) >= 2 for h in hits)}")
        print(f"  {'':<14}{'all':<10}{len(ps):>6}  {'':<{10 * len(states)}}   {frac(both)}")

    def per_image(ps, keep):
        got = collections.defaultdict(list)
        for p in ps:
            if p["arm"] in SAT and p["draw"] in keep:
                got[p["sc"].id].append(p["v"].plan_succeeds)
        return {i: statistics.mean(v) for i, v in got.items()}

    def interval(ds):
        return statistics.mean(ds), 1.96 * statistics.stdev(ds) / math.sqrt(len(ds))

    print("\n10. Noise floor, change in PLAN-SUCCEEDS on the satisfiable lists averaged over"
          f" {n_img} images, in points")
    for name, ps in plans.items():
        halves, means = [], []
        for a in itertools.combinations(draws, 2):
            for b in itertools.combinations([d for d in draws if d not in a], 2):
                if a < b:
                    x, y = per_image(ps, a), per_image(ps, b)
                    m, h = interval([x[i] - y[i] for i in sorted(x)])
                    means.append(100.0 * m)
                    halves.append(100.0 * h)
        h2 = statistics.median(halves)
        print(f"  {name:<14}two draws against two others, {len(halves)} splits: mean difference"
              f" {min(means):+.1f} to {max(means):+.1f}; 95% half-width, median {h2:.1f}."
              f" Projected: {len(draws)} draws {h2 * math.sqrt(2 / len(draws)):.1f},"
              f" one draw {h2 * math.sqrt(2):.1f}")
    x, y = per_image(plans["verdict-first"], draws), per_image(plans["baseline"], draws)
    m, h = interval([x[i] - y[i] for i in sorted(x)])
    print(f"  verdict-first minus baseline, all {len(draws)} draws: {100 * m:+.1f},"
          f" 95% interval {100 * (m - h):+.1f} to {100 * (m + h):+.1f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
