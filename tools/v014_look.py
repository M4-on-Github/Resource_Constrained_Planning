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
     v0.13 (36 flagged, 10 and 8 confirmed), so they are provisional.

Run from the repository root inside the analysis container:
    python3 tools/v014_look.py
"""
import collections
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from tools import v014 as V  # noqa: E402
from tools.d14 import key, pct, rows, verdicts  # noqa: E402


def main() -> int:
    dec = json.loads(V.DECODING.read_text(encoding="utf-8"))
    bad, gens = V.gen_halts(dec, V.test_images())
    print("generation halt checks:", "; ".join(bad) if bad else "none")
    if bad:
        return 2
    draws = range(1, dec["draws"] + 1)
    pairs = {name: V.join(gens[name], rows(x)) for name, _, _, x in V.STAGE_B}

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
    return 0


if __name__ == "__main__":
    sys.exit(main())
