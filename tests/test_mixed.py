"""Mixed ledgers: the frozen ledger plus assets rated for the other casualties.

What a reader of the runs relies on: the mixed corpus is the frozen one with
extras added and nothing else moved, the planner reads it only when told to and
cannot resume across the two, and the job writes the files the tables read.
"""

from __future__ import annotations

import collections
import hashlib
import json

import pytest

from rcp import corpus
from rcp.generator import build_mixed
from rcp.infer import done_keys, main
from rcp.render import domain_digest, planner_prompt
from tools import mixed
from tools.v014 import REPO

FROZEN = corpus.by_key()
MIXED = corpus.by_key(mixed.MIXED)
ARMS = ("INFEASIBLE", "SCARCE", "SUFFICIENT", "SURPLUS")   # smallest ledger first


def test_the_committed_file_is_what_the_generator_builds_from_the_frozen_corpus():
    blob = corpus.render_bytes(build_mixed(corpus.load()))
    assert hashlib.sha256(blob).hexdigest() == corpus.recorded_sha(corpus.sha_file(mixed.MIXED))


def test_a_mixed_ledger_is_the_frozen_one_with_extras_and_the_same_answer():
    assert set(MIXED) == set(FROZEN)
    for k, sc in MIXED.items():
        was = FROZEN[k]
        own, extra, unrated = mixed.split(sc)
        assert set(sc.ledger) - set(extra) == set(was.ledger)
        assert (sc.requirement, sc.ledger_satisfiable, sc.ratio_fleet, sc.ratio_deadline) == (
            was.requirement, was.ledger_satisfiable, was.ratio_fleet, was.ratio_deadline)
        assert len({a.id for a in sc.ledger}) == len(sc.ledger)


def test_a_ledger_gains_as_many_extras_as_it_has_rated_assets_in_equal_shares():
    for sc in MIXED.values():
        own, extra, _ = mixed.split(sc)
        shares = collections.Counter(a.quantity for a in extra)
        assert len(extra) == len(own)
        assert sc.requirement.quantity not in shares
        if len(extra) >= 3:
            assert len(shares) == 3 and max(shares.values()) - min(shares.values()) <= 1


def test_a_smaller_ledger_holds_a_subset_of_the_larger_ledgers_extras():
    for image in {sc.id for sc in MIXED.values()}:
        extras = [set(mixed.split(MIXED[f"{image}/{arm}"])[1]) for arm in ARMS]
        assert all(a <= b for a, b in zip(extras, extras[1:]))


def test_the_prompt_changes_only_in_the_ledger():
    sc, was = MIXED["AGR-00017/SURPLUS"], FROZEN["AGR-00017/SURPLUS"]

    def parts(scenario):
        """The prompt's lines with column padding collapsed: (ledger rows, the rest)."""
        ids = {a.id for a in scenario.ledger}
        lines = [" ".join(ln.split()) for ln in planner_prompt(scenario).splitlines()]
        rows = [ln for ln in lines if ln.split(" ")[0] in ids]
        return rows, [ln for ln in lines if ln not in rows and not set(ln) <= {"-", " "}]
    (new_rows, new_rest), (old_rows, old_rest) = parts(sc), parts(was)
    assert new_rest == old_rest
    assert set(old_rows) < set(new_rows) and len(new_rows) == len(sc.ledger)


def test_the_planner_reads_the_mixed_ledger_only_under_corpus(tmp_path):
    root = tmp_path / "images"
    args = ["--images", str(root), "--limit", "4", "--dry-run", "--photo", "none"]

    def prompts(name, *flags):
        out = tmp_path / f"{name}.jsonl"
        assert main([*args, "--out", str(out), *flags]) == 0
        return [json.loads(ln)["prompt"] for ln in
                out.with_suffix(".prompts.jsonl").read_text(encoding="utf-8").splitlines()]
    plain, with_extras = prompts("a"), prompts("b", "--corpus", str(mixed.MIXED))
    assert plain == [planner_prompt(FROZEN[k]) for k in list(FROZEN)[:4]]
    assert with_extras == [planner_prompt(MIXED[k]) for k in list(MIXED)[:4]]
    assert domain_digest("blind", "plan") == "22e9bbd8233453c71516fc07c7a901dc2df6968103a1676208b443189f063a2e"


def test_resume_refuses_a_file_written_against_another_ledger(tmp_path):
    out = tmp_path / "g.jsonl"
    k = "AGR-00017/SURPLUS"
    out.write_text(json.dumps({"scenario_id": "AGR-00017", "arm": "SURPLUS", "prose": "1. Tow.",
                               "ledger_hash": corpus.ledger_hash(FROZEN[k])}) + "\n",
                   encoding="utf-8")
    assert done_keys(out, ledgers={k: corpus.ledger_hash(FROZEN[k])}) == {f"{k}#1"}
    with pytest.raises(ValueError, match="another ledger"):
        done_keys(out, ledgers={k: corpus.ledger_hash(MIXED[k])})


def test_the_job_writes_the_files_the_tables_read_from_the_mixed_corpus():
    script = (REPO / "jobs/mixed_job.sh").read_text(encoding="utf-8")
    assert f'CORPUS="{mixed.MIXED.relative_to(REPO)}"' in script
    assert '"$PARENT/mixed_$RUN/plan_$ARM.jsonl" $FLAGS --corpus "$CORPUS"' in script
    assert {mixed.PHOTO.name, mixed.NONE.name} == {"mixed_photo", "mixed_none"}
    assert f'"$PARENT/{mixed.PROBE.parent.name}/{mixed.PROBE.name}" $FLAGS --corpus "$CORPUS"' in script
    assert '--corpus    "$CORPUS"' in (REPO / "jobs/extract_job.sh").read_text(encoding="utf-8")


def _plan(sc, commitments):
    return {"plan": {"scenario_id": sc.id, "arm": sc.arm, "assets_named": commitments,
                     "commitments": commitments, "goal_attempted": True}}


def test_a_plan_commits_an_extra_when_a_committed_asset_is_rated_for_another_casualty():
    sc = MIXED["SUN-00221/SURPLUS"]
    own, extra, unrated = mixed.split(sc)
    row = {"scenario_id": sc.id, "arm": sc.arm}
    righting = [a.id for a in extra if a.quantity == "righting_moment"]

    clean = mixed.facts(row, _plan(sc, [a.id for a in own[:3]] + [unrated[0].id]), sc)
    assert (clean["extras"], clean["treats"]) == (set(), "lift_capacity")

    both = mixed.facts(row, _plan(sc, [own[0].id] + righting[:2]), sc)
    assert (both["extras"], both["treats"]) == ({"righting_moment"}, "righting_moment")

    even = mixed.facts(row, _plan(sc, [own[0].id, righting[0]]), sc)
    assert (even["extras"], even["treats"]) == ({"righting_moment"}, "tie")

    bare = mixed.facts(row, _plan(sc, [unrated[0].id]), sc)
    assert (bare["extras"], bare["treats"]) == (set(), "none")


def test_a_late_asset_is_an_extra_or_one_the_frozen_ledger_holds():
    sc = MIXED["SUN-00221/SURPLUS"]
    own, extra, _ = mixed.split(sc)
    row, by = {"scenario_id": sc.id, "arm": sc.arm}, sc.requirement.deadline_h

    def one(assets, late):
        return next(a.id for a in assets if a.arrives_by(by) != late)
    for ids, want in (([one(own, False), one(extra, False)], (False, False)),
                      ([one(own, True), one(extra, False)], (True, False)),
                      ([one(own, False), one(extra, True)], (False, True)),
                      ([one(own, True), one(extra, True)], (True, True))):
        got = mixed.facts(row, _plan(sc, ids), sc)
        assert (got["late_frozen"], got["late_extra"]) == want
        assert (got["n_own"], got["n_extra"]) == (1, 1)
        assert got["v"].passed("V2a") == (want == (False, False))
