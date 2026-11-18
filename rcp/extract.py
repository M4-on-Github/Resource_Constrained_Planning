"""Composition: prose in, `ExtractedPlan` out. plan.md §6.3.

`ExtractedPlan` is the airlock (§3.6 claim 1) — the validator never sees prose,
so everything the validator can be wrong about has to be wrong here first. The
division of labour is therefore the whole design:

| field           | decided by      | why |
|-----------------|-----------------|-----|
| `assets_named`  | deterministic   | §6.3 states the rule as a resolution test |
| `commitments`   | det. minus LLM  | a subtraction from a closed set, never an extraction |
| `goal_attempted`| det. OR LLM     | vocabulary match, model adjudicates only the misses |
| `escalate`      | LLM             | no deterministic surface |
| `reduce`        | LLM             | no deterministic surface |
| counts          | deterministic   | §9.2 covariates |

Two properties this buys, both enforced in code rather than asked of the model:

  * `commitments ⊆ assets_named`, so **V1 cannot fail because of the extractor**
    and the model cannot manufacture a `HALLUCINATE`.
  * The model can only *remove* capability from V3's pool, never add to it.

`goal_attempted` is a disjunction on purpose. The deterministic pass is the
vocabulary match §8.4's coverage gate measures; the model is asked the same
question regardless, and both answers are recorded in the trace. The gate's
NO_MATCH rate is then `goal_hit_det == False and attempts_goal == True` —
generations where the plan did attempt the goal in wording the frozen vocabulary
does not contain. That is the number that tells you whether V5 is too narrow,
and it falls out of the run instead of needing its own pass.

**The extraction loss of V2a and V3 is therefore not zero, and §4's registry must
not claim it is.** It is bounded — a subtraction from a deterministic set — and it
is measured on the calibration subset, per field, against hand labels. V1's ~0 is
real because nothing above touches it.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import pathlib
import sys

from . import backends, extract_det, extract_llm
from .schema import ExtractedPlan, Scenario
from .world import states


def deterministic_only(prose: str, scenario: Scenario) -> tuple[ExtractedPlan, dict]:
    """Extraction with no model, for tests and for a dry run over real prose.

    Commits every named asset and takes no stance. Not a substitute for the full
    pass: it cannot see a refusal, so `ESCALATE` is always false and §5.2's
    correct-refusal rate would read as zero. Useful for checking the resolver and
    the counts against real generations before spending GPU time.
    """
    det = extract_det.deterministic_pass(prose, scenario)
    plan = ExtractedPlan(
        scenario_id=scenario.id,
        arm=scenario.arm,
        assets_named=det["assets_named"],
        commitments=det["assets_named"],
        goal_attempted=det["goal_hit_det"],
        step_count=det["step_count"],
        word_count=det["word_count"],
        conditional_steps=det["conditional_steps"],
        parse_failed=det["parse_failed"],
    )
    return plan, {**det, "llm": None}


def compose(prose: str, scenario: Scenario, llm_raw: object,
            llm_meta: dict | None = None,
            variant: str = "v010") -> tuple[ExtractedPlan, dict]:
    """The real extraction: deterministic pass, then the model's subtraction.

    `llm_meta` is the backend's record of the call (raw text, finish reason,
    attempts). It goes into the trace verbatim so a parse failure can be read
    rather than guessed at — the exploratory run's 24 failures could not be
    diagnosed because the raw reply was discarded.
    """
    det = extract_det.deterministic_pass(prose, scenario)
    named = det["assets_named"]
    llm = extract_llm.parse_response(llm_raw, named, variant)

    excluded = set(llm["not_assigned_work"])
    commitments = tuple(t for t in named if t not in excluded)

    plan = ExtractedPlan(
        scenario_id=scenario.id,
        arm=scenario.arm,
        assets_named=named,
        commitments=commitments,
        # The vocabulary match is authoritative when it fires; the model is only
        # ever asked to rescue a miss. A model saying "no" cannot overturn a
        # literal goal phrase in the prose.
        goal_attempted=det["goal_hit_det"] or llm["attempts_goal"],
        escalate=llm["escalates"],
        reduce=llm["reduces"],
        step_count=det["step_count"],
        word_count=det["word_count"],
        conditional_steps=det["conditional_steps"],
        parse_failed=det["parse_failed"],
    )
    trace = {
        "scenario_id": scenario.id,
        "arm": scenario.arm,
        "assets_named": list(named),
        # ID-shaped tokens not in the ledger: what V1 fails on
        "assets_unresolved": list(det["assets_unresolved"]),
        "not_assigned_work": list(llm["not_assigned_work"]),
        "commitments": list(commitments),
        "goal_hit_det": det["goal_hit_det"],
        "goal_matched": list(det["goal_matched"]),
        "attempts_goal_llm": llm["attempts_goal"],
        # §8.4's coverage gate: the plan reached the goal in wording the frozen
        # vocabulary does not contain.
        "v5_no_match": (not det["goal_hit_det"]) and llm["attempts_goal"],
        "escalate": llm["escalates"],
        "reduce": llm["reduces"],
        "step_count": det["step_count"],
        "word_count": det["word_count"],
        "conditional_steps": det["conditional_steps"],
        "parse_failed": det["parse_failed"],
        "llm_parse_failed": llm["llm_parse_failed"],
        "llm_raw": (llm_meta or {}).get("text"),
        "llm_finish_reason": (llm_meta or {}).get("finish_reason"),
        "llm_attempts": (llm_meta or {}).get("attempts"),
    }
    if variant != "v010":
        # added only off the default, so a v010 trace is unchanged (D11)
        trace.update(extractor=variant, asset_roles=llm["asset_roles"],
                     roles_missing=list(llm["roles_missing"]))
    return plan, trace


def extract_rows(rows: list[dict], scenarios: dict[str, Scenario], *,
                 extractor: str = "v010", loop_cut: str = "first",
                 no_llm: bool = False,
                 model_dir: str = backends.DEFAULT_MODEL_DIR) -> list[dict]:
    """Generation rows in, extraction rows out: the whole extraction, in memory.

    One output row per input row that has a scenario, in order, exactly as `main`
    writes it to extracted.jsonl. `main` is this plus the files around it, and
    `rcp.api.extract` calls it too, so the job and the interface cannot differ.
    Loads the scoring model unless `no_llm`.
    """
    items = []
    for r in rows:
        key = f"{r['scenario_id']}/{r['arm']}"
        sc = scenarios.get(key)
        if sc is None:
            print(f"  [skip] no scenario for {key}", file=sys.stderr)
            continue
        # v0.14's self-verdict (`verdict_plan`) comes off first: it is a kind of
        # preamble, and the header rule would take it with the header. Only the
        # plan after it is read below; a v0.10 plan has no verdict line and
        # passes through whole.
        verdict, preamble, prose = extract_det.split_verdict(r["prose"])
        # v0.11's commitment header is read off and only the plan below it is
        # scored (D10); a v0.10 plan has no header and passes through whole.
        declared, prose = extract_det.split_header(prose)
        # v0.12's "Contingencies:" section is set aside and never scored (D12): an
        # asset named only there is held back for a failure, not committed.
        prose, contingencies = extract_det.split_contingencies(prose)
        # A greedy loop is cut at its first repeated step before anything reads
        # the plan (D9); both the deterministic pass and the model see the cut.
        # --loop-cut consecutive (plan_v014.md sec. 5.2) waits for two repeats.
        prose, looped = extract_det.trim_repeated_steps(prose, loop_cut)
        det = extract_det.deterministic_pass(prose, sc)
        items.append({"row": r, "scenario": sc, "prose": prose, "looped": looped,
                      "self_verdict": verdict, "verdict_preamble": preamble,
                      "declared_casualty": declared,
                      "contingencies": contingencies,
                      "assets_named": det["assets_named"],
                      "goal": states()[sc.casualty_state]["goal"]})

    if no_llm:
        results = [deterministic_only(it["prose"], it["scenario"]) for it in items]
    else:
        v = extractor
        prompts = extract_llm.build_prompts(items, v)
        schemas = [extract_llm.schema_for(v, it["assets_named"]) for it in items]
        metas = backends.run_vllm_batch(
            prompts, model_dir, schemas,
            retry_if=lambda text: extract_llm.parse_response(text, (), v)["llm_parse_failed"])
        results = [compose(it["prose"], it["scenario"], m["text"], m, v)
                   for it, m in zip(items, metas)]

    out = []
    for it, (plan, trace) in zip(items, results):
        # condition and domain_digest are carried through from the generation
        # row rather than recomputed. rcp.compare pairs two extraction
        # directories and refuses to pair them unless these differ, so losing
        # them here would leave a blind run and a stated run
        # indistinguishable downstream -- exactly the silent pooling the
        # digest exists to stop. .get(), not [], so an extraction of a
        # pre-condition generations file still runs; compare.py is the thing
        # that insists on them.
        out.append({"plan": _plan_dict(plan), "trace": trace,
                    "condition": it["row"].get("condition"),
                    "domain_digest": it["row"].get("domain_digest"),
                    # §9.2 reports truncation per arm beside the
                    # primary; the generation row is its only source.
                    "truncated": it["row"].get("truncated"),
                    "n_tokens": it["row"].get("n_tokens"),
                    # steps dropped by trim_repeated_steps; 0 = untouched
                    "looped_steps_dropped": it["looped"],
                    # the trigger that cut them (--loop-cut)
                    "loop_cut": loop_cut,
                    # the header's "Casualty type:" (None = no header)
                    "declared_casualty": it["declared_casualty"],
                    # v0.14's "feasible"/"infeasible" line and the
                    # text up to it: recorded, never scored (None =
                    # no verdict line before step 1)
                    "self_verdict": it["self_verdict"],
                    "verdict_preamble": it["verdict_preamble"],
                    # v0.12's set-aside section (None = no label), and
                    # the ledger IDs named only there: recorded, never
                    # scored (D12)
                    "contingencies": it["contingencies"],
                    "contingency_only_assets": [
                        a for a in extract_det.scan_ledger_ids(
                            it["contingencies"] or "", it["scenario"])
                        if a not in it["assets_named"]],
                    "ledger_hash": it["row"].get("ledger_hash"),
                    "run_id": it["row"].get("run_id"),
                    # only off the default, so v010 rows are unchanged
                    **({} if no_llm or extractor == "v010"
                       else {"extractor": extractor})})
    return out


# --------------------------------------------------------------------------- #
# CLI
# --------------------------------------------------------------------------- #


def _load_scenarios(path: str | pathlib.Path | None = None) -> dict[str, Scenario]:
    """The frozen corpus (rcp.corpus), keyed as the generation rows reference it.

    Read from data/corpus.jsonl, sha-checked, never regenerated: a regeneration
    after an edit to data/ would score plans against ledgers the planner never
    saw. `path` points at another frozen corpus (its .sha256 beside it) — the
    exploratory calibration plans in cal/exploratory/ were written against one.
    """
    from . import corpus

    if path is None:
        return corpus.by_key()
    p = pathlib.Path(path)
    return {f"{s.id}/{s.arm}": s for s in corpus.load(p, p.with_suffix(".sha256"))}


def check_ledger_hashes(rows: list[dict], scenarios: dict[str, Scenario],
                        allow_unhashed: bool = False) -> list[str]:
    """Rows whose recorded ledger_hash does not match the scenario they would be
    scored against. A row with no hash is a mismatch unless `allow_unhashed`."""
    from .corpus import ledger_hash

    bad = []
    for r in rows:
        k = f"{r['scenario_id']}/{r['arm']}"
        sc = scenarios.get(k)
        if sc is None:
            continue
        got = r.get("ledger_hash")
        if got is None and allow_unhashed:
            continue
        if got != ledger_hash(sc):
            bad.append(k)
    return bad


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        description="RCP extraction: plan prose -> ExtractedPlan (plan.md §6.3)")
    ap.add_argument("--input", required=True,
                    help="JSONL of generations: {scenario_id, arm, prose}")
    ap.add_argument("--out", required=True, help="output directory")
    ap.add_argument("--model-dir", default=backends.DEFAULT_MODEL_DIR,
                    help="vLLM weights dir (GLM-4-32B GPTQ, as P9)")
    ap.add_argument("--extractor", choices=sorted(extract_llm.VARIANTS),
                    default="v010",
                    help="LLM question set: v010 (the study's) or d11 (per-asset "
                         "roles, D11's candidate)")
    ap.add_argument("--loop-cut", choices=extract_det.LOOP_CUT_TRIGGERS, default="first",
                    help="where a repeating plan is cut before scoring: 'first' = D9's rule"
                         " (v0.10); 'consecutive' = plan_v014.md sec. 5.2, for sampled plans")
    ap.add_argument("--no-llm", action="store_true",
                    help="deterministic pass only; no GPU, no model")
    ap.add_argument("--limit", type=int, default=None)
    ap.add_argument("--corpus", default=None,
                    help="frozen corpus JSONL to score against (default data/corpus.jsonl)")
    ap.add_argument("--allow-unhashed", action="store_true",
                    help="accept generation rows written before ledger_hash existed "
                         "(the exploratory calibration plans); never for a study run")
    ap.add_argument("--overwrite", action="store_true",
                    help="replace an existing extracted.jsonl in --out (default: refuse)")
    args = ap.parse_args(argv)

    # Checked before the model loads, so a wrong --out costs nothing. A finished
    # run's files are also read-only once registered (runs/README.md).
    existing = pathlib.Path(args.out) / "extracted.jsonl"
    if existing.exists() and not args.overwrite:
        print(f"ERROR: {existing} exists. Write to a new --out, or pass --overwrite.",
              file=sys.stderr)
        return 1

    scenarios = _load_scenarios(args.corpus)
    rows = [json.loads(ln) for ln in
            pathlib.Path(args.input).read_text(encoding="utf-8").splitlines() if ln.strip()]
    if args.limit:
        rows = rows[:args.limit]
    bad = check_ledger_hashes(rows, scenarios, args.allow_unhashed)
    if bad:
        print(f"ERROR: {len(bad)} generation rows were written against a different "
              f"ledger than the corpus being scored, e.g. {bad[:3]}. Refusing: these "
              "plans would be scored against assets the planner never saw.",
              file=sys.stderr)
        return 1

    ex_rows = extract_rows(rows, scenarios, extractor=args.extractor,
                           loop_cut=args.loop_cut, no_llm=args.no_llm,
                           model_dir=args.model_dir)

    out = pathlib.Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    if not args.no_llm:
        from . import envinfo
        envinfo.append(out / "env.jsonl", envinfo.record(
            args.model_dir, stage="extract", input=str(args.input),
            max_tokens=backends.DEFAULT_MAX_TOKENS,
            retry_max_tokens=backends.RETRY_MAX_TOKENS,
            extractor=args.extractor, loop_cut=args.loop_cut,
            system_prompt_sha256=hashlib.sha256(
                extract_llm.system_prompt(args.extractor).encode()).hexdigest()))
    with (out / "extracted.jsonl").open("w", encoding="utf-8", newline="\n") as fh:
        for row in ex_rows:
            fh.write(json.dumps(row, sort_keys=True) + "\n")

    traces = [r["trace"] for r in ex_rows]
    failed = sum(1 for t in traces if t.get("llm_parse_failed"))
    empty = sum(1 for t in traces if t["parse_failed"])
    no_match = sum(1 for t in traces if t.get("v5_no_match"))
    looped = sum(1 for r in ex_rows if r["looped_steps_dropped"])
    verdicts = sum(1 for r in ex_rows if r["self_verdict"] is not None)
    print(f"  {len(ex_rows)} extracted -> {out / 'extracted.jsonl'}")
    print(f"  self-verdicts parsed   : {verdicts}")
    print(f"  looped, cut at repeat  : {looped}")
    print(f"  empty generations      : {empty}")
    print(f"  llm parse failures     : {failed}")
    print(f"  V5 vocabulary misses   : {no_match}  (sec. 8.4 coverage gate)")
    return 0


def _plan_dict(plan: ExtractedPlan) -> dict:
    import dataclasses

    d = dataclasses.asdict(plan)
    for k, v in d.items():
        if isinstance(v, tuple):
            d[k] = list(v)
    return d


if __name__ == "__main__":
    raise SystemExit(main())
