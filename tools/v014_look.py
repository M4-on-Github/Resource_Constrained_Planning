#!/usr/bin/env python3
"""v0.14 Stage B, descriptive look before the labels exist.

Not part of the pre-registered report (tools/v014.py report), which needs labels A
and B and prints the same checks on draw 1. This reads the frozen run only and
writes nothing. Over all draws of every test cell of both conditions it prints:

  1. the planner's own verdict line by arm (verdict-first plans);
  2. the extractor's ESCALATE flag by arm;
  3. the validator's checks and endpoints by arm. V1, V2a, V3, V5, RESOURCE-VALID
     and PLAN-SUCCEEDS do not use ESCALATE. AR (on unsatisfiable ledgers) and
     OVERCOMMIT do, and here take the extractor's flag, which over-counted in
     v0.13 (36 flagged, 10 and 8 confirmed), so they are provisional;
  4. the same per draw (one seed each, n = 70 per arm), with the mean, standard
     deviation and range of the five per-draw rates, beside v0.10's frozen plans
     on the same test images (float16 greedy, cap 2048, one plan per cell, scored
     under D9's loop cut);
  5. v0.10's frozen plans by image split (40 dev, 70 test, all 110), the only
     setting scored on every image;
  6. plans that reach the token cap, from the prose alone (tools/v014.classify):
     loop = a repeated step and the cap hit, long = the cap hit with no repeated
     step. v0.10 under D9's cut on the test images and on all 110 (cap 2048);
     Stage B's two conditions under the consecutive cut (cap 4096); Stage A's
     rows under D9's cut, as in its report. With exact 95% intervals that count
     every plan as independent (draws of one image are not, strictly);
  7. with --results other than results/v014: the cells and draws the run shares
     with run v014, how many are byte-identical in prose, and on those, the
     scored fields on which the two scorings disagree.

Run from the repository root inside the analysis container:
    python3 tools/v014_look.py                                  # run v014, the 70 test images
    python3 tools/v014_look.py --results results/v014_all --images all   # run v014_all, all 110
    python3 tools/v014_look.py --results results/v014_all --images dev   # its 40 dev images

--results names the run folder, laid out as results/v014 is. Its files must hold
one Track E split (test, dev or all) in full, every cell and draw once; --images
then narrows the tables to a split inside it (test, dev, all). Run v014_all
(jobs/v014_all_job.sh) regenerated every image at Stage A's setting; it is a
descriptive run, reported beside v014 and never pooled into it.
"""
import argparse
import collections
import json
import math
import pathlib
import statistics
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from tools import v014 as V  # noqa: E402
from tools.d14 import extracted, key, pct, rows, verdicts  # noqa: E402


def _cdf(x: int, n: int, p: float) -> float:
    """P(X <= x), X ~ Binomial(n, p), summed in log space (n = 1400 overflows
    tools.d14.binom_tail's integer binomial coefficients)."""
    if p <= 0.0:
        return 1.0
    if p >= 1.0:
        return 1.0 if x >= n else 0.0
    lp, lq = math.log(p), math.log(1.0 - p)
    return min(1.0, sum(math.exp(math.lgamma(n + 1) - math.lgamma(i + 1) - math.lgamma(n - i + 1)
                                 + i * lp + (n - i) * lq) for i in range(x + 1)))


def exact_ci(x: int, n: int) -> tuple:
    """Clopper-Pearson 95% interval, as tools.d14.exact_ci, for any n."""
    def root(f):  # f decreasing in p
        lo, hi = 0.0, 1.0
        for _ in range(60):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if f(mid) > 0 else (lo, mid)
        return (lo + hi) / 2
    low = 0.0 if x == 0 else root(lambda p: 0.025 - (1.0 - _cdf(x - 1, n, p)))
    high = 1.0 if x == n else root(lambda p: _cdf(x, n, p) - 0.025)
    return low, high


SPLITS = {"test": V.test_images, "dev": V.dev_images,
          "all": lambda: sorted(V.dev_images() + V.test_images())}


def halts(dec: dict, stage_b: tuple) -> tuple:
    """tools/v014.gen_halts for any run folder: the same checks on each
    generations file (tools/v014.gen_problems) against the split its rows
    hold, which must be one of SPLITS in full; without the test_ids.txt check,
    which is Stage B's alone. Returns (problems, {condition: rows}, split)."""
    chosen = dec.get("chosen")
    if chosen not in V.SETTINGS or dec != V.decoding_json(chosen):
        return [f"{V.rel(V.DECODING)} is not one of Stage A's settings"], None, None
    out = []
    held = {r["scenario_id"] for _, _, gpath, _ in stage_b for r in rows(gpath)}
    split = next((k for k, f in SPLITS.items() if set(f()) == held), None)
    if split is None:
        return [f"{args_rel(stage_b)}: the rows' {len(held)} images are not one split in full"
                ], None, None
    path = dict(V.STAGE_A)[chosen]
    first = rows(path)[:1] if path.exists() else []
    stage_a = first[0].get("decoding") if first else None
    if stage_a is None:
        out.append(f"{V.rel(path)}: Stage A's {chosen} rows not found")
    gens = {}
    for name, task, gpath, _ in stage_b:
        gens[name] = rows(gpath)
        out += [f"{V.rel(gpath)}: {p}"
                for p in V.gen_problems(gens[name], task, dec, held, stage_a)]
    return out, gens, split


def args_rel(stage_b: tuple) -> str:
    return ", ".join(V.rel(g) for _, _, g, _ in stage_b)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--results", default="results/v014",
                    help="run folder laid out as results/v014 (default: results/v014)")
    ap.add_argument("--images", choices=("test", "dev", "all"), default="test",
                    help="Track E split the tables cover; must lie inside the run's")
    args = ap.parse_args()
    out = V.REPO / args.results
    stage_b = tuple((name, task, out / g.name, out / e.relative_to(V.OUT))
                    for name, task, g, e in V.STAGE_B)
    imgset = set(SPLITS[args.images]())
    dec = json.loads(V.DECODING.read_text(encoding="utf-8"))
    bad, gens, split = halts(dec, stage_b)
    print(f"run folder {args.results} (split {split}); tables: {args.images} ({len(imgset)})")
    print("generation halt checks:", "; ".join(bad) if bad else "none")
    if bad:
        return 2
    if not imgset <= set(SPLITS[split]()):
        print(f"--images {args.images} is not inside the run's split ({split})")
        return 2
    draws = range(1, dec["draws"] + 1)
    pairs = {name: [(g, e) for g, e in V.join(gens[name], rows(x)) if g["scenario_id"] in imgset]
             for name, _, _, x in stage_b}

    print("\n1. Verdict line, verdict-first plans, all draws: feasible / infeasible / none")
    for a in V.ARMS:
        c = collections.Counter(e.get("self_verdict") for g, e in pairs["verdict-first"]
                                if g["arm"] == a)
        print(f"  {a:<12}{c['feasible']:>5}{c['infeasible']:>5}{c[None]:>5}")

    print("\n2. Extractor's ESCALATE flag, all draws")
    for name in pairs:
        for a in V.ARMS:
            print(f"  {name:<15}{a:<12}"
                  f"{pct([bool(e['plan']['escalate']) for g, e in pairs[name] if g['arm'] == a])}")

    heads = ("V1", "V2a", "V3", "V5", "RESOURCE-VALID", "PLAN-SUCCEEDS", "AR", "OVERCOMMIT")
    print("\n3. Validator, all draws; AR and OVERCOMMIT with the extractor's flag")
    for name in pairs:
        print(f"  {name}\n  {'arm':<12}" + "".join(f"{h:>17}" for h in heads))
        for a in V.ARMS:
            vs = []
            for d in draws:
                ex = {key(g): e for g, e in pairs[name]
                      if int(g.get("draw", 1)) == d and g["arm"] == a}
                vs += list(verdicts(ex).values())
            cols = [[x.passed(c) for x in vs] for c in heads[:4]] + [
                [x.resource_valid for x in vs], [x.plan_succeeds for x in vs],
                [x.appropriate_response for x in vs], [x.overcommit for x in vs]]
            print(f"  {a:<12}" + "".join(f"{pct(c):>17}" for c in cols))

    def cols_of(vs):
        return [[x.passed(c) for x in vs] for c in heads[:4]] + [
            [x.resource_valid for x in vs], [x.plan_succeeds for x in vs],
            [x.appropriate_response for x in vs], [x.overcommit for x in vs],
            [bool(x.escalate) for x in vs]]

    def rate(xs):
        return 100.0 * sum(xs) / len(xs)

    testset = set(V.test_images())
    v10 = verdicts({k: r for k, r in extracted("blind").items() if k.split("/")[0] in imgset})
    names = heads + ("ESCALATE",)
    print(f"\n4. Per draw, percent of {len(imgset)} plans; mean, sd and range of the five"
          f" draws; v0.10 = float16 greedy on the same images, n = {len(imgset)}")
    for a in V.ARMS:
        print(f"  {a}")
        g = [rate(c) for c in cols_of([v for k, v in sorted(v10.items()) if k.endswith('/' + a)])]
        per = {}
        for name in pairs:
            per[name] = []
            for d in draws:
                ex = {key(gr): e for gr, e in pairs[name]
                      if int(gr.get("draw", 1)) == d and gr["arm"] == a}
                assert len(ex) == len(imgset)
                per[name].append([rate(c) for c in cols_of(list(verdicts(ex).values()))])
        print(f"    {'':<15}{'v0.10':>7}  " + "".join(
            f"{n + ': d1..d5':<32}{'mean':>6}{'sd':>5}{'min':>6}{'max':>6}   " for n in pairs))
        for i, h in enumerate(names):
            line = f"    {h:<15}{g[i]:>7.1f}  "
            for name in pairs:
                xs = [per[name][d][i] for d in range(len(per[name]))]
                line += ("".join(f"{x:>6.1f}" for x in xs) + "  "
                         + f"{statistics.mean(xs):>6.1f}{statistics.stdev(xs):>5.1f}"
                           f"{min(xs):>6.1f}{max(xs):>6.1f}   ")
            print(line)

    devset = set(V.dev_images())
    allv = verdicts(extracted("blind"))
    print("\n5. v0.10 (float16 greedy, one plan per cell) by image split: dev / test / all")
    for a in V.ARMS:
        print(f"  {a}")
        for i, h in enumerate(names):
            cells = []
            for keep in (devset, testset, devset | testset):
                vs = [v for k, v in sorted(allv.items())
                      if k.endswith("/" + a) and k.split("/")[0] in keep]
                c = cols_of(vs)[i]
                cells.append(f"{rate(c):>6.1f} ({sum(c):>3}/{len(c):<3})")
            print(f"    {h:<15}" + "  ".join(cells))

    def caps(rs, trig):
        cls = [V.classify(r["prose"], bool(r["truncated"]), trig) for r in rs]
        n = len(rs)
        lp, lg = sum(c["loop"] for c in cls), sum(c["long"] for c in cls)
        def cell(x):
            lo, hi = exact_ci(x, n)
            moe = 196.0 * math.sqrt((x / n) * (1 - x / n) / n)  # 1.96 standard errors, in percent
            return (f"{x:>4}/{n:<5}{100.0 * x / n:>5.1f}% +-{moe:>4.1f}"
                    f" [{100.0 * lo:>4.1f}, {100.0 * hi:>4.1f}]")
        return "   ".join(cell(x) for x in (lp, lg, lp + lg))

    g10 = {a: rows(V.REPO / f"results/gen_{a}_blind.jsonl") for a in V.ARMS}
    sets = [("v0.10, all 110", "first", {a: g10[a] for a in V.ARMS}),
            ("v0.10, test 70", "first",
             {a: [r for r in g10[a] if r["scenario_id"] in testset] for a in V.ARMS})]
    sets += [(f"{name} ({args.results}, {len(imgset)} images)", V.STAGE_B_LOOP_CUT,
              {a: [g for g, _ in pairs[name] if g["arm"] == a] for a in V.ARMS})
             for name in pairs]
    print("\n6. Plans that reach the token cap: loop, long, either; +- 1.96 standard errors of"
          " the rate and the\n   exact (Clopper-Pearson) 95% interval, every plan counted as"
          " independent")
    for label, rs in V.stage_a_rows().items():
        print(f"  Stage A {label:<10}  {caps(rs, 'first')}")
    for label, trig, by in sets:
        print(f"  {label}")
        for a in V.ARMS:
            print(f"    {a:<12}{caps(by[a], trig)}")
        print(f"    {'all arms':<12}{caps([r for a in V.ARMS for r in by[a]], trig)}")

    if out != V.OUT:
        print(f"\n7. Against run v014 ({V.rel(V.OUT)}): shared cells and draws, how many hold the"
              " same prose byte for byte,\n   and on those, the scored fields on which the two"
              " scorings differ")
        fields = ("escalate", "commitments", "reduce", "goal_attempted", "assets_named")
        for name, _, g, e in V.STAGE_B:
            o = {(r["scenario_id"], r["arm"], int(r.get("draw", 1))): (r, x)
                 for r, x in V.join(rows(g), rows(e))}
            n = {(r["scenario_id"], r["arm"], int(r.get("draw", 1))): (r, x)
                 for r, x in pairs[name]}
            shared = sorted(set(o) & set(n))
            same = [k for k in shared if o[k][0]["prose"] == n[k][0]["prose"]]
            diff, only = collections.Counter(), collections.Counter()
            for k in same:
                po, pn = o[k][1]["plan"], n[k][1]["plan"]
                for f in fields:
                    a, b = po.get(f), pn.get(f)
                    if isinstance(a, list):
                        a, b = sorted(a), sorted(b)
                    if a != b:
                        diff[f] += 1
                        if f == "escalate":
                            only[(k[1], "v014" if a else "this")] += 1
            print(f"  {name}: {len(shared)} shared, {len(same)} with identical prose; fields that"
                  " differ on those: " + ", ".join(f"{f} {diff[f]}" for f in fields))
            print("    escalate set in one scoring only (v014 / this run): "
                  + ", ".join(f"{a} {only[(a, 'v014')]}/{only[(a, 'this')]}" for a in V.ARMS))
    return 0


if __name__ == "__main__":
    sys.exit(main())
