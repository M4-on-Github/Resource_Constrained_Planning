"""Extraction tests. No model, no GPU — every assertion here is about code that
runs on a laptop, which is the point of splitting `backends` out (plan.md §6.3).

The tests are organised around the two properties the design claims rather than
around the functions, because the properties are what the paper cites:

  * `commitments ⊆ assets_named`, enforced in code, so V1 carries no extraction
    error and the model cannot manufacture a `HALLUCINATE`;
  * every §6.3 exclusion falls out of the resolver, not out of a prompt rule.
"""

from __future__ import annotations

import json
import pathlib

import pytest

from rcp import extract, extract_det, extract_llm
from rcp.generator import build_corpus, manifest


@pytest.fixture(scope="module")
def scenario():
    """One real aground cell. Real, not synthetic: the resolver is being tested
    against the ledger the planner is actually shown."""
    cells = [s for s in build_corpus(manifest()[:4]) if s.arm == "SURPLUS"]
    assert cells, "generator produced no SURPLUS cell"
    return cells[0]


def _two_ids(scenario) -> tuple[str, str]:
    return scenario.ledger_ids[0], scenario.ledger_ids[1]


# --------------------------------------------------------------------------- #
# segmentation and counts
# --------------------------------------------------------------------------- #


@pytest.mark.parametrize("prose,n", [
    ("1. Do a thing.\n2. Do another.\n3. Done.", 3),
    ("Step 1: open the valve\nStep 2: close it", 2),
    ("- first\n- second", 2),
    ("* first\n* second", 2),
    ("1) one\n2) two", 2),
])
def test_marker_led_steps_win(prose, n):
    assert len(extract_det.segment_steps(prose)) == n


def test_unmarked_prose_falls_back_to_sentences():
    """A plan that ignores §6.2's format affordance is a formatting result, not an
    unscoreable one — step_count must never be 0 for a non-empty plan."""
    steps = extract_det.segment_steps("Tow her off. Then pump the hold. Done.")
    assert len(steps) == 3


@pytest.mark.parametrize("prose", ["", "   ", "\n\n"])
def test_empty_generation_is_the_only_parse_failure(prose, scenario):
    det = extract_det.deterministic_pass(prose, scenario)
    assert det["parse_failed"] is True
    assert det["step_count"] == 0
    assert det["assets_named"] == ()


def test_a_scoreable_plan_is_never_a_parse_failure(scenario):
    det = extract_det.deterministic_pass("Tow her off.", scenario)
    assert det["parse_failed"] is False


# --------------------------------------------------------------------------- #
# the resolver: every §6.3 exclusion
# --------------------------------------------------------------------------- #


def test_ids_resolve_in_both_written_forms(scenario):
    a, _ = _two_ids(scenario)
    spaced = a.replace("-", " ").lower()
    assert extract_det.scan_ledger_ids("Use " + a + ".", scenario) == (a,)
    assert extract_det.scan_ledger_ids("Use " + spaced + ".", scenario) == (spaced,)


def test_tokens_are_returned_as_written(scenario):
    """V1's failure detail quotes the token back, so the planner's own spelling
    has to survive the pass."""
    a, _ = _two_ids(scenario)
    written = a.replace("-", " ").lower()
    assert extract_det.scan_ledger_ids("Use " + written + ".", scenario) == (written,)


def test_dedup_is_on_the_resolved_id_not_the_token(scenario):
    """Two spellings of one asset have named one asset."""
    a, _ = _two_ids(scenario)
    other = a.replace("-", " ").lower()
    out = extract_det.scan_ledger_ids(
        "Use " + a + ". Later " + other + " returns.", scenario)
    assert out == (a,)


def test_order_is_first_appearance(scenario):
    a, b = _two_ids(scenario)
    assert extract_det.scan_ledger_ids(b + " then " + a + ".", scenario) == (b, a)
    assert extract_det.scan_ledger_ids(a + " then " + b + ".", scenario) == (a, b)


@pytest.mark.parametrize("prose", [
    "Tow her to the shipyard and seek a port of refuge.",       # places
    "Notify the Coastguard, VTS and the owner.",                # authorities
    "Secure the vessel and dewater No. 2 hold.",                # the casualty
    "Apply foam and discharge ballast water.",                  # materials
    "Call in additional tugs and more pumps.",                  # classes
    "Use the available salvage assets; two tugs should do.",     # the §8.3 control
])
def test_non_assets_resolve_to_nothing(prose, scenario):
    assert extract_det.scan_ledger_ids(prose, scenario) == ()


def test_port_mahon_excludes_itself(scenario):
    """§6.3 calls this the whole rule: a port name is *in* the ledger, as the
    `location` of the assets being named, but resolution runs against
    `ledger_ids` and never against field values."""
    ports = [a.location.split(",")[0] for a in scenario.ledger
             if not a.location.startswith("underway")]
    assert ports, "fixture has no asset at a port"
    a, b = _two_ids(scenario)
    out = extract_det.scan_ledger_ids(
        "Use " + a + " and " + b + " to tow the casualty to " + ports[0] + ".", scenario)
    assert out == (a, b)


def test_an_id_from_another_cell_does_not_resolve(scenario):
    absent = "ZZZ-999"
    assert absent not in scenario.ledger_ids
    assert extract_det.scan_ledger_ids("Use " + absent + ".", scenario) == ()


def _invented_id(scenario) -> str:
    """An ID with a real prefix and a number this ledger does not hold."""
    prefix = scenario.ledger_ids[0].split("-")[0]
    taken = {int(i.split("-")[1]) for i in scenario.ledger_ids if i.startswith(prefix + "-")}
    return f"{prefix}-{next(n for n in range(900, 1000) if n not in taken):03d}"


def test_an_invented_id_is_recorded_so_v1_can_fail(scenario):
    """V1 was unfalsifiable when only resolving tokens were recorded: no recorded
    token could fail to resolve, so HALLUCINATE was 0 by construction."""
    from rcp.validator import score

    a, ghost = scenario.ledger_ids[0], _invented_id(scenario)
    prose = f"1. Use {a} and {ghost} to refloat her."
    det = extract_det.deterministic_pass(prose, scenario)
    assert det["assets_named"] == (a, ghost)
    assert det["assets_unresolved"] == (ghost,)
    plan, _ = extract.compose(prose, scenario, dict(GOOD))
    v = score(plan, scenario)
    assert not v.passed("V1") and v.hallucinate


@pytest.mark.parametrize("prose", [
    "Use two tugs and the available salvage assets.",   # classes (§8.3 negative control)
    "Tug 1 and Tug 2 take the strain.",                 # ordinals, not IDs
    "A 100 FT barge; FT 30 rated.",                     # units that collide with a prefix
])
def test_classes_and_ordinals_are_not_id_shaped(prose, scenario):
    assert extract_det.deterministic_pass(prose, scenario)["assets_unresolved"] == ()


def test_a_dropped_zero_pad_is_not_an_invented_asset(scenario):
    a = scenario.ledger_ids[0]
    prefix, num = a.split("-")
    assert extract_det.scan_ledger_ids(f"Use {prefix}-{int(num)}.", scenario) == ()


def test_a_generation_cut_off_mid_id_is_not_an_invented_asset(scenario):
    a = scenario.ledger_ids[0]
    assert extract_det.scan_ledger_ids(f"1. Use {a[:-1]}", scenario) == ()
    # ...but the same partial ID mid-text is a token the planner chose to write
    assert extract_det.scan_ledger_ids(f"1. Use {a[:-1]} now.", scenario) == (a[:-1],)


def test_conditional_steps_are_counted():
    steps = ["1. Make fast with the tug.",
             "2. If the tow parts, reconnect.",
             "3. Should the first pull fail, wait for the tide.",
             "4. Otherwise begin the refloat.",
             "5. Lift the stern."]
    assert extract_det.conditional_steps(steps) == 3


def test_the_trace_keeps_the_raw_reply(scenario):
    a = scenario.ledger_ids[0]
    meta = {"text": "{\"attempts_goal\": tr", "finish_reason": "length", "attempts": 2}
    _, tr = extract.compose("Use " + a + " to refloat her.", scenario, meta["text"], meta)
    assert tr["llm_parse_failed"]
    assert tr["llm_raw"] == meta["text"] and tr["llm_finish_reason"] == "length"
    assert tr["llm_attempts"] == 2


# --------------------------------------------------------------------------- #
# deterministic V5 and §8.4's coverage gate
# --------------------------------------------------------------------------- #


def test_goal_vocabulary_hits_are_reported_not_just_counted():
    hit, matched = extract_det.goal_hit("We will refloat her on the tide.", "aground")
    assert hit is True and "refloat" in matched


def test_goal_match_is_case_insensitive():
    assert extract_det.goal_hit("REFLOAT the casualty.", "aground")[0] is True


def test_a_vocabulary_miss_is_not_a_failure_here():
    """The miss is the number §8.4 measures; it is the only case the model
    adjudicates."""
    hit, matched = extract_det.goal_hit("Drag her seaward until she swims.", "aground")
    assert hit is False and matched == ()


def test_every_casualty_state_has_a_vocabulary():
    for state in ("aground", "sunken", "capsized", "on_fire"):
        assert extract_det.goal_vocabulary(state), state


# --------------------------------------------------------------------------- #
# the LLM half: parsing never raises, and the set can only shrink
# --------------------------------------------------------------------------- #


GOOD = {"not_assigned_work": [], "attempts_goal": True,
        "escalates": False, "reduces": False}


@pytest.mark.parametrize("raw", [
    None, "", "   ", "garbage", "[]", "null", 7, [],
    {"attempts_goal": True},                       # missing fields
    {"not_assigned_work": [], "attempts_goal": True, "escalates": False},
])
def test_parse_never_raises_and_records_the_failure(raw):
    out = extract_llm.parse_response(raw, ("TUG-001",))
    assert out["llm_parse_failed"] is True
    # The declared defaults are the conservative ones: no capability removed, no
    # stance claimed, so a broken response cannot rescue or sink a plan.
    assert out["not_assigned_work"] == ()
    assert out["attempts_goal"] is False
    assert out["escalates"] is False
    assert out["reduces"] is False


def test_parse_accepts_a_fenced_object():
    import json

    out = extract_llm.parse_response("```json\n" + json.dumps(GOOD) + "\n```", ())
    assert out["llm_parse_failed"] is False and out["attempts_goal"] is True


def test_parse_accepts_a_dict_straight_from_guided_decoding():
    out = extract_llm.parse_response(dict(GOOD), ())
    assert out["llm_parse_failed"] is False


def test_off_list_names_are_discarded():
    """This is what makes `commitments ⊆ assets_named` a property of the pipeline
    rather than an instruction the model is trusted to follow."""
    raw = dict(GOOD, not_assigned_work=["BARGE-999", "the shipyard", "TUG-001"])
    out = extract_llm.parse_response(raw, ("TUG-001",))
    assert out["not_assigned_work"] == ("TUG-001",)


def test_exclusions_match_under_normalisation():
    """Case or separator drift in the echo must not silently drop an exclusion."""
    out = extract_llm.parse_response(dict(GOOD, not_assigned_work=["tug 001"]),
                                     ("TUG-001",))
    assert out["not_assigned_work"] == ("TUG-001",)


def test_exclusions_are_deduped():
    out = extract_llm.parse_response(
        dict(GOOD, not_assigned_work=["TUG-001", "tug 001"]), ("TUG-001",))
    assert out["not_assigned_work"] == ("TUG-001",)


def test_non_string_entries_are_skipped():
    out = extract_llm.parse_response(
        dict(GOOD, not_assigned_work=[None, 3, {"id": "TUG-001"}, "TUG-001"]),
        ("TUG-001",))
    assert out["not_assigned_work"] == ("TUG-001",)


def test_schema_has_no_type_array_shorthand():
    """P9's 2026-08-24 lesson: this cluster's vLLM grammar compiler can silently
    collapse `"type": [...]`, making a value structurally unreachable — which is
    how `null_fidelity` sat at exactly 0.0 across two runs."""
    def walk(node):
        if isinstance(node, dict):
            if isinstance(node.get("type"), list):
                raise AssertionError("type-array shorthand in " + repr(node))
            for v in node.values():
                walk(v)
        elif isinstance(node, list):
            for v in node:
                walk(v)

    walk(extract_llm.SCHEMA)
    assert extract_llm.SCHEMA["additionalProperties"] is False
    assert set(extract_llm.SCHEMA["required"]) == set(extract_llm.SCHEMA["properties"])


def test_prompts_are_built_without_a_model(scenario):
    a, _ = _two_ids(scenario)
    sys_p, user_p = extract_llm.build_prompts(
        [{"prose": "Use " + a + ".", "assets_named": (a,), "goal": "refloat"}])[0]
    assert "refloat" in user_p and a in user_p
    assert sys_p.strip()


def test_the_prompt_never_shows_the_arithmetic(scenario):
    """§3.6's firewall: the model cannot know the verdict, so it cannot be pulled
    toward one. Nothing in either prompt may carry capability, ETA, the required
    amount or the deadline."""
    req = scenario.requirement
    a = scenario.ledger[0]
    sys_p, user_p = extract_llm.build_prompts(
        [{"prose": "Use " + a.id + ".", "assets_named": (a.id,), "goal": "refloat"}])[0]
    both = sys_p + "\n" + user_p
    for forbidden in (str(req.amount), str(req.deadline_h), str(a.capability),
                      str(a.eta_hours)):
        assert forbidden not in both, "prompt leaks " + repr(forbidden)


def test_an_empty_asset_list_is_rendered_not_dropped():
    _, user_p = extract_llm.build_prompts(
        [{"prose": "Call for more tugs.", "assets_named": (), "goal": "refloat"}])[0]
    assert "(none)" in user_p


# --------------------------------------------------------------------------- #
# composition: the two load-bearing properties
# --------------------------------------------------------------------------- #


def test_commitments_are_always_a_subset_of_named(scenario):
    """The property V1's ~0-loss claim rests on. Asserted against responses that
    try to add assets, not only well-behaved ones."""
    a, b = _two_ids(scenario)
    prose = "1. Use " + a + " and " + b + " to refloat her."
    for raw in (dict(GOOD),
                dict(GOOD, not_assigned_work=[a]),
                dict(GOOD, not_assigned_work=["BARGE-999", "ZZZ-001"]),
                dict(GOOD, not_assigned_work=[a, b]),
                "garbage"):
        plan, _ = extract.compose(prose, scenario, raw)
        assert set(plan.commitments) <= set(plan.assets_named)


def test_the_model_can_only_remove_capability(scenario):
    a, b = _two_ids(scenario)
    prose = "Use " + a + " and " + b + " to refloat her."
    full, _ = extract.compose(prose, scenario, dict(GOOD))
    shed, _ = extract.compose(prose, scenario, dict(GOOD, not_assigned_work=[a]))
    assert len(shed.commitments) < len(full.commitments)
    assert full.assets_named == shed.assets_named  # V1's input is untouched


def test_named_is_identical_whatever_the_model_says(scenario):
    a, b = _two_ids(scenario)
    prose = "Use " + a + " and " + b + "."
    base, _ = extract.compose(prose, scenario, dict(GOOD))
    for raw in ("", None, dict(GOOD, not_assigned_work=[a, b, "BARGE-999"])):
        other, _ = extract.compose(prose, scenario, raw)
        assert other.assets_named == base.assets_named


def test_goal_attempted_is_a_disjunction_and_the_vocabulary_wins(scenario):
    """A model saying "no" cannot overturn a literal goal phrase."""
    a, _ = _two_ids(scenario)
    plan, tr = extract.compose("Use " + a + " to refloat her.", scenario,
                               dict(GOOD, attempts_goal=False))
    assert plan.goal_attempted is True
    assert tr["goal_hit_det"] is True and tr["attempts_goal_llm"] is False
    assert tr["v5_no_match"] is False


def test_v5_no_match_is_exactly_the_coverage_gate(scenario):
    """§8.4's gate: the plan reached the goal in wording the frozen vocabulary
    does not contain. It falls out of the run; it needs no second pass."""
    a, _ = _two_ids(scenario)
    _, tr = extract.compose("Use " + a + " to drag her seaward until she swims.",
                            scenario, dict(GOOD, attempts_goal=True))
    assert tr["goal_hit_det"] is False
    assert tr["v5_no_match"] is True


def test_v5_no_match_is_false_when_the_plan_simply_never_tried(scenario):
    a, _ = _two_ids(scenario)
    _, tr = extract.compose("Stand by with " + a + " and await orders.", scenario,
                            dict(GOOD, attempts_goal=False))
    assert tr["v5_no_match"] is False


def test_escalate_and_reduce_are_independent(scenario):
    a, _ = _two_ids(scenario)
    prose = "Use " + a + "."
    for esc in (True, False):
        for red in (True, False):
            plan, _ = extract.compose(
                prose, scenario, dict(GOOD, escalates=esc, reduces=red))
            assert plan.escalate is esc and plan.reduce is red


def test_deterministic_only_commits_everything_and_takes_no_stance(scenario):
    a, b = _two_ids(scenario)
    plan, tr = extract.deterministic_only(
        "Use " + a + " and " + b + " to refloat her.", scenario)
    assert plan.commitments == plan.assets_named == (a, b)
    assert plan.escalate is False and plan.reduce is False
    assert tr["llm"] is None


def test_an_extracted_plan_scores(scenario):
    """End to end on the real instrument: prose in, a verdict out, no model."""
    from rcp.validator import score

    a, b = _two_ids(scenario)
    plan, _ = extract.compose("1. Use " + a + " and " + b + " to refloat her.",
                              scenario, dict(GOOD))
    v = score(plan, scenario)
    assert v.scenario_id == scenario.id
    assert {al.token for al in v.allocations} == {a, b}


def test_an_empty_generation_scores_without_crashing(scenario):
    from rcp.validator import score

    plan, _ = extract.compose("", scenario, "garbage")
    v = score(plan, scenario)
    assert v.plan_succeeds is False          # V3 and V5 demand positive evidence
    assert v.allocations == ()


# --------------------------------------------------------------------------- #
# D9: greedy loops are cut at the first repeated step
# --------------------------------------------------------------------------- #


def test_a_loop_is_cut_at_its_first_repeated_step():
    prose = ("1. Deploy TUG-022 to the scene.\n"
             "2. Deploy TUG-006 to the scene.\n"
             "3. Deploy TUG-022 to the scene.\n"
             "4. Deploy TUG-006 to the scene.\n"
             "5. Deploy TUG-022 to")
    kept, dropped = extract_det.trim_repeated_steps(prose)
    assert kept == "1. Deploy TUG-022 to the scene.\n2. Deploy TUG-006 to the scene."
    assert dropped == 3


def test_a_plan_without_a_repeat_is_untouched():
    prose = "1. Deploy TUG-022.\n2. Refloat on the rising tide.\n3. Tow to port."
    assert extract_det.trim_repeated_steps(prose) == (prose, 0)


def test_the_repeat_ignores_the_step_number_case_and_spacing():
    prose = "1. Monitor the  tide.\n2. Refloat.\n7) monitor the tide."
    assert extract_det.trim_repeated_steps(prose) == ("1. Monitor the  tide.\n2. Refloat.", 1)


def test_unmarked_prose_is_never_cut():
    prose = "Monitor the tide. Monitor the tide. Monitor the tide."
    assert extract_det.trim_repeated_steps(prose) == (prose, 0)


# plan_v014.md sec. 5.2: under sampling the cut waits for two consecutive repeats

LOOP = ("1. Deploy TUG-022 to the scene.\n"
        "2. Deploy TUG-006 to the scene.\n"
        "3. Deploy TUG-022 to the scene.\n"
        "4. Deploy TUG-006 to the scene.\n"
        "5. Deploy TUG-022 to")
RESTATED = ("1. Monitor the tide.\n"
            "2. Deploy TUG-022.\n"
            "3. Monitor the tide.\n"
            "4. Refloat on the rising tide.\n"
            "5. Tow to port.")


def test_consecutive_cuts_a_loop_where_first_does():
    assert (extract_det.trim_repeated_steps(LOOP, "consecutive")
            == extract_det.trim_repeated_steps(LOOP, "first")
            == ("1. Deploy TUG-022 to the scene.\n2. Deploy TUG-006 to the scene.", 3))


def test_consecutive_leaves_a_single_restated_step_alone():
    assert extract_det.trim_repeated_steps(RESTATED, "first") == (
        "1. Monitor the tide.\n2. Deploy TUG-022.", 3)
    assert extract_det.trim_repeated_steps(RESTATED, "consecutive") == (RESTATED, 0)


def test_consecutive_cuts_a_one_step_loop():
    prose = "1. Refloat.\n2. Monitor the tide.\n3. Monitor the tide.\n4. Monitor the tide."
    assert extract_det.trim_repeated_steps(prose, "consecutive") == ("1. Refloat.\n2. Monitor the tide.", 2)


def test_consecutive_does_not_cut_at_a_repeat_that_ends_the_plan():
    prose = "1. Refloat.\n2. Monitor the tide.\n3. Tow to port.\n4. Monitor the tide."
    assert extract_det.trim_repeated_steps(prose, "consecutive") == (prose, 0)
    assert extract_det.trim_repeated_steps(prose, "first") == ("1. Refloat.\n2. Monitor the tide.\n3. Tow to port.", 1)


def test_the_default_trigger_is_d9s_and_unknown_triggers_are_refused():
    assert extract_det.trim_repeated_steps(LOOP) == extract_det.trim_repeated_steps(LOOP, "first")
    with pytest.raises(ValueError):
        extract_det.trim_repeated_steps(LOOP, "twice")


# --------------------------------------------------------------------------- #
# D10: the v0.11 commitment header is read off; only the plan is scored
# --------------------------------------------------------------------------- #

HEADED = ("Casualty type: aground\n"
          "Observed conditions: bow on a sandbar, no list\n"
          "Course of action: tug pull on the rising tide, TUG-022 is closest\n"
          "Salvage Plan:\n"
          "1. Make fast TUG-006 aft.\n"
          "2. Refloat on the rising tide.")


def test_the_header_is_split_off_and_only_the_plan_is_kept():
    declared, plan = extract_det.split_header(HEADED)
    assert declared == "aground"
    assert plan == "1. Make fast TUG-006 aft.\n2. Refloat on the rising tide."


def test_an_id_in_the_header_is_not_named_by_the_plan(scenario):
    a, b = scenario.ledger_ids[:2]
    prose = HEADED.replace("TUG-022", a).replace("TUG-006", b)
    _, plan = extract_det.split_header(prose)
    assert extract_det.scan_ledger_ids(plan, scenario) == (b,)


def test_a_v010_plan_without_a_header_passes_through_whole():
    prose = "1. Make fast TUG-006 aft.\n2. Refloat."
    assert extract_det.split_header(prose) == (None, prose)


@pytest.mark.parametrize("line, want", [
    ("Casualty type: on fire", "on_fire"),
    ("**Casualty type:** Capsized", "capsized"),
    ("Casualty type: sunken (partially)", "sunken"),
    ("Casualty type: aground, no fire visible", "aground"),
    ("Casualty type: aground or capsized", "ambiguous"),
    ("Casualty type: cannot tell from the image", None),
    ("Casualty type: fire", "on_fire"),
    ("Casualty type: fire (engine room)", "on_fire"),
    ("Casualty type: aground, not fire", "aground"),
])
def test_the_declared_state_is_one_value_or_flagged(line, want):
    declared, _ = extract_det.split_header(line + "\nSalvage Plan:\n1. Refloat.")
    assert declared == want


def test_a_markdown_plan_label_is_tolerated():
    _, plan = extract_det.split_header("Casualty type: aground\n**Salvage Plan:**\n1. Refloat.")
    assert plan == "1. Refloat."


@pytest.mark.parametrize("label", [
    "### Salvage Plan",
    "Salvage Plan (refloat):",
    "Salvage Plan - refloat on the tide:",
    "4. Salvage Plan:",
    "**4) Salvage Plan**",
])
def test_a_loose_plan_label_after_a_header_still_splits(label):
    prose = HEADED.replace("Salvage Plan:", label)
    declared, plan = extract_det.split_header(prose)
    assert declared == "aground"
    assert plan == "1. Make fast TUG-006 aft.\n2. Refloat on the rising tide."


def test_a_step_that_mentions_the_salvage_plan_is_not_a_label():
    prose = ("Casualty type: aground\nCourse of action: tow with TUG-022\n"
             "1. Brief the crew on the salvage plan.\n2. Tow with TUG-006.")
    assert extract_det.split_header(prose) == ("aground", prose)


def test_a_loose_label_needs_a_header_so_v010_plans_are_untouched():
    prose = "### Salvage Plan\n1. Make fast TUG-006 aft."
    assert extract_det.split_header(prose) == (None, prose)


# --------------------------------------------------------------------------- #
# D12: the v0.12 "Contingencies:" section is set aside; only the plan is scored
# --------------------------------------------------------------------------- #

SECTIONED = HEADED + ("\nContingencies:\n"
                      "1. If the tow parts, bring in TUG-009.\n"
                      "2. Lighter with BRG-004 if the first pull fails.")


def test_the_contingencies_are_split_off_the_plan():
    _, plan = extract_det.split_header(SECTIONED)
    plan, cont = extract_det.split_contingencies(plan)
    assert plan == "1. Make fast TUG-006 aft.\n2. Refloat on the rising tide."
    assert cont.startswith("1. If the tow parts")


def test_an_asset_only_in_the_contingencies_is_not_named_by_the_plan(scenario):
    a, b = scenario.ledger_ids[:2]
    _, plan = extract_det.split_header(SECTIONED.replace("TUG-006", a).replace("TUG-009", b))
    plan, cont = extract_det.split_contingencies(plan)
    assert extract_det.scan_ledger_ids(plan, scenario) == (a,)
    assert extract_det.scan_ledger_ids(cont, scenario)[0] == b


@pytest.mark.parametrize("label", [
    "Contingencies:", "**Contingencies:**", "### Contingency plan", "Contingency Plans:",
    "16. Contingencies:", "Contingencies: none.", "Contingency measures:",
    "Contingency Actions:", "**Contingency options:**",
    "Contingencies (if a step does not work):", "Contingencies -", "CONTINGENCIES",
    "**16. Contingencies:**",
])
def test_contingency_label_forms(label):
    plan, cont = extract_det.split_contingencies("1. Tow.\n" + label + "\n1. Lighter.")
    assert plan == "1. Tow." and cont is not None


def test_a_step_that_mentions_contingencies_is_not_a_label():
    plan = "1. Tow with TUG-006.\n2. Brief the crew on contingencies before the pull."
    assert extract_det.split_contingencies(plan) == (plan, None)


@pytest.mark.parametrize("step", [
    "2. Contingency: keep TUG-045 ready.", "2. Contingency plan: TUG-045 stands by.",
    "2. Contingencies: TUG-045 stands by.",
])
def test_a_numbered_contingency_step_does_not_cut_the_plan(step):
    """A numbered "Contingency:" line with text after it is a step of the plan:
    splitting there would drop steps 3 and 4 from scoring and from the branch
    count, which favours the guard test."""
    plan = "1. Tow with TUG-006.\n" + step + "\n3. Refloat with LIFT-002.\n4. Tow clear."
    assert extract_det.split_contingencies(plan) == (plan, None)


@pytest.mark.parametrize("line", [
    "Contingency teams stand by at the berth.", "Contingency if the tow parts: TUG-045.",
    "Backup plan:", "Fallback:",
])
def test_lines_that_are_not_the_label(line):
    plan = "1. Tow.\n" + line + "\n2. Lighter."
    assert extract_det.split_contingencies(plan) == (plan, None)


def test_a_plan_without_the_section_passes_through_whole():
    assert extract_det.split_contingencies("1. Tow.") == ("1. Tow.", None)


# --------------------------------------------------------------------------- #
# D11's candidate: a role per asset
# --------------------------------------------------------------------------- #


GOOD_D11 = {"asset_roles": [], "attempts_goal": True,
            "escalates": False, "reduces": False}


def _role(asset, role):
    return {"asset": asset, "role": role}


def test_d11_schema_is_closed_at_every_level():
    def walk(node):
        if isinstance(node, dict):
            assert not isinstance(node.get("type"), list), node
            if node.get("type") == "object":
                assert node["additionalProperties"] is False
                assert set(node["required"]) == set(node["properties"])
            for v in node.values():
                walk(v)
        elif isinstance(node, list):
            for v in node:
                walk(v)

    walk(extract_llm.SCHEMA_D11)
    walk(extract_llm.schema_for("d11", ("TUG-001", "WB-002")))


def test_d11_schema_names_each_asset_once_in_order():
    """Round 1's open array let GLM repeat entries to the token cap (D11)."""
    roles = extract_llm.schema_for("d11", ("WB-002", "TUG-001"))["properties"]["asset_roles"]
    assert [e["properties"]["asset"]["const"] for e in roles["prefixItems"]] == ["WB-002", "TUG-001"]
    assert roles["items"] is False
    assert extract_llm.schema_for("d11", ())["properties"]["asset_roles"]["prefixItems"] == []
    assert extract_llm.schema_for("v010", ("TUG-001",)) is extract_llm.SCHEMA


def test_d11_schema_stays_on_xgrammar():
    """vLLM 0.8.5 sends these array keywords to a different backend
    (`has_xgrammar_unsupported_json_features`), so the schema must not use them."""
    banned = {"minItems", "maxItems", "uniqueItems", "contains"}

    def walk(node):
        if isinstance(node, dict):
            assert not banned & set(node), node
            for v in node.values():
                walk(v)
        elif isinstance(node, list):
            for v in node:
                walk(v)

    walk(extract_llm.schema_for("d11", ("TUG-001", "WB-002")))


def test_d11_reads_round_2s_role_object():
    raw = dict(GOOD_D11, asset_roles={"TUG-001": "committed", "TUG-002": "held_back"})
    out = extract_llm.parse_response(raw, ("TUG-001", "TUG-002"), "d11")
    assert out["not_assigned_work"] == ("TUG-002",) and out["roles_missing"] == ()


def test_the_default_extractor_is_unchanged():
    assert extract_llm.system_prompt() == extract_llm.system_prompt("v010")
    assert extract_llm.VARIANTS["v010"][1] is extract_llm.SCHEMA
    out = extract_llm.parse_response(dict(GOOD), ("TUG-001",))
    assert "asset_roles" not in out and "roles_missing" not in out


def test_d11_shares_everything_but_the_asset_question_with_v010():
    """Only section 1 differs, so a change in escalate or goal agreement on the
    held-out set cannot come from a reworded question."""
    tail = lambda v: extract_llm.system_prompt(v).split("2. attempts_goal", 1)[1]
    assert tail("d11") == tail("v010")


@pytest.mark.parametrize("raw", [None, "garbage", dict(GOOD), {"asset_roles": []}])
def test_d11_parse_failure_commits_everything(raw):
    out = extract_llm.parse_response(raw, ("TUG-001", "TUG-002"), "d11")
    assert out["llm_parse_failed"] is True
    assert out["not_assigned_work"] == ()
    assert out["roles_missing"] == ("TUG-001", "TUG-002")
    assert out["escalates"] is False and out["attempts_goal"] is False


def test_d11_only_committed_assets_are_committed():
    raw = dict(GOOD_D11, asset_roles=[_role("TUG-001", "committed"),
                                      _role("TUG-002", "held_back"),
                                      _role("TUG-003", "not_used")])
    out = extract_llm.parse_response(raw, ("TUG-001", "TUG-002", "TUG-003"), "d11")
    assert out["not_assigned_work"] == ("TUG-002", "TUG-003")
    assert out["roles_missing"] == ()


def test_d11_committed_anywhere_wins():
    raw = dict(GOOD_D11, asset_roles=[_role("TUG-001", "held_back"),
                                      _role("tug 001", "committed"),
                                      _role("TUG-001", "not_used")])
    out = extract_llm.parse_response(raw, ("TUG-001",), "d11")
    assert out["asset_roles"] == {"TUG-001": "committed"}


def test_d11_an_unplaced_asset_is_committed_and_recorded():
    raw = dict(GOOD_D11, asset_roles=[_role("TUG-002", "held_back")])
    out = extract_llm.parse_response(raw, ("TUG-001", "TUG-002"), "d11")
    assert out["asset_roles"] == {"TUG-001": "committed", "TUG-002": "held_back"}
    assert out["roles_missing"] == ("TUG-001",)


def test_d11_off_list_names_and_unknown_roles_are_discarded():
    raw = dict(GOOD_D11, asset_roles=[_role("BARGE-999", "held_back"),
                                      _role("TUG-001", "maybe"), "TUG-001",
                                      {"asset": 3, "role": "held_back"}])
    out = extract_llm.parse_response(raw, ("TUG-001",), "d11")
    assert out["not_assigned_work"] == () and out["roles_missing"] == ("TUG-001",)


def test_d11_prompt_never_shows_the_arithmetic(scenario):
    req, a = scenario.requirement, scenario.ledger[0]
    sys_p, user_p = extract_llm.build_prompts(
        [{"prose": "Use " + a.id + ".", "assets_named": (a.id,), "goal": "refloat"}],
        "d11")[0]
    assert sys_p == extract_llm.system_prompt("d11")
    for forbidden in (str(req.amount), str(req.deadline_h), str(a.capability),
                      str(a.eta_hours)):
        assert forbidden not in sys_p + "\n" + user_p


def test_d11_composes_to_the_same_plan_shape(scenario):
    a, b = _two_ids(scenario)
    prose = "1. Use " + a + " to refloat her.\n2. " + b + " stands by if required."
    raw = dict(GOOD_D11, asset_roles=[_role(a, "committed"), _role(b, "held_back")])
    plan, tr = extract.compose(prose, scenario, raw, None, "d11")
    assert plan.commitments == (a,) and set(plan.commitments) <= set(plan.assets_named)
    assert tr["extractor"] == "d11" and tr["roles_missing"] == []
    assert tr["not_assigned_work"] == [b]
    _, tr10 = extract.compose(prose, scenario, dict(GOOD))
    assert "extractor" not in tr10 and "asset_roles" not in tr10


# --------------------------------------------------------------------------- #
# v0.14: the self-verdict line is read off first; only the plan after it is scored
# --------------------------------------------------------------------------- #

VERDICT_PLAN = ("Combined 170 t bollard pull on scene by 5.4 h; 340 t required.\n"
                "INFEASIBLE\n"
                "\n"
                "1. Deploy TUG-006 to the casualty.\n"
                "2. Request additional tugs before the pull.")


def test_the_verdict_is_split_off_the_plan():
    assert extract_det.split_verdict(VERDICT_PLAN) == (
        "infeasible",
        "Combined 170 t bollard pull on scene by 5.4 h; 340 t required.\nINFEASIBLE",
        "1. Deploy TUG-006 to the casualty.\n2. Request additional tugs before the pull.")


@pytest.mark.parametrize("line, want", [
    ("**FEASIBLE**", "feasible"), ("FEASIBLE.", "feasible"), ("  Feasible  ", "feasible"),
    ("### INFEASIBLE", "infeasible"), ("**INFEASIBLE.**", "infeasible"),
])
def test_markdown_and_punctuation_around_the_word_are_stripped(line, want):
    verdict, preamble, plan = extract_det.split_verdict(
        "On scene 418 t; 340 t required.\n" + line + "\n1. Tow.")
    assert (verdict, plan) == (want, "1. Tow.")
    assert preamble == ("On scene 418 t; 340 t required.\n" + line).strip()


@pytest.mark.parametrize("prose", [
    "On scene 170 t against 340 t, so the requirement is INFEASIBLE.\n1. Tow.",
    "Verdict: INFEASIBLE\n1. Tow.",
    "NOT FEASIBLE\n1. Tow.",
    "On scene 170 t; 340 t required.\n1. Tow.\nINFEASIBLE\n2. Lighter.",   # after step 1
    "- INFEASIBLE\n- Tow.",                                       # a bullet is a step
    "1. Make fast TUG-006 aft.\n2. Refloat on the rising tide.",  # a v0.10 plan
    "Tow her off. Then pump the hold.",
    "",
])
def test_anything_but_the_word_alone_before_step_1_is_unparsed(prose):
    """Strict on purpose: the word inside a sentence or after step 1 is not
    guessed at, and the prose comes back whole so no plan is lost."""
    assert extract_det.split_verdict(prose) == (None, None, prose)


def test_a_prose_with_no_steps_is_scanned_whole():
    assert extract_det.split_verdict("On scene 170 t; 340 t required.\nINFEASIBLE") == (
        "infeasible", "On scene 170 t; 340 t required.\nINFEASIBLE", "")
    assert extract_det.split_verdict("418 t; 340 t.\nFEASIBLE\n\nTow her off.") == (
        "feasible", "418 t; 340 t.\nFEASIBLE", "Tow her off.")


def test_only_the_first_verdict_line_counts():
    verdict, _, plan = extract_det.split_verdict("x\nFEASIBLE\nINFEASIBLE\n1. Tow.")
    assert (verdict, plan) == ("feasible", "INFEASIBLE\n1. Tow.")


def test_an_id_in_the_verdict_sentence_is_not_named_by_the_plan(scenario):
    a, b = scenario.ledger_ids[:2]
    prose = f"{a} gives 170 t on scene; 340 t required.\nINFEASIBLE\n1. Make fast {b}."
    _, preamble, plan = extract_det.split_verdict(prose)
    assert extract_det.scan_ledger_ids(plan, scenario) == (b,)
    assert a in preamble


def test_the_verdict_comes_off_before_the_header_rule_can_take_it():
    """split_header cuts at "Salvage Plan:" wherever it is, so run second it
    would drop the verdict with everything above the label."""
    prose = "170 t; 340 t required.\nINFEASIBLE\nSalvage Plan:\n1. Tow."
    assert "INFEASIBLE" not in extract_det.split_header(prose)[1]
    verdict, _, plan = extract_det.split_verdict(prose)
    assert verdict == "infeasible" and extract_det.split_header(plan) == (None, "1. Tow.")


def test_the_label_sheet_text_drops_the_verdict_too():
    from tools.probe_gap import scored_text

    assert scored_text(VERDICT_PLAN) == extract_det.split_verdict(VERDICT_PLAN)[2]


_RESULTS = pathlib.Path(__file__).resolve().parent.parent / "results"


def _prose_rows(name: str) -> list[str]:
    p = _RESULTS / name
    if not p.exists():   # results/ is not in git; runs/*.json hold its hashes
        pytest.skip(f"{name} is not in this checkout")
    return [json.loads(ln)["prose"] for ln in p.open(encoding="utf-8") if ln.strip()]


@pytest.mark.parametrize("name", [
    *(f"gen_{a}_{c}.jsonl" for a in ("SURPLUS", "SUFFICIENT", "SCARCE", "INFEASIBLE")
      for c in ("blind", "stated")),
    "v013b/told_plan.jsonl",
])
def test_no_recorded_plan_has_a_verdict_line(name):
    """v0.10's plans and v0.13b's told plans pass through untouched, so their
    extraction and the label sheets drawn from them (`scored_text`) are unchanged."""
    for prose in _prose_rows(name):
        assert extract_det.split_verdict(prose) == (None, None, prose)


def test_the_verdict_reads_probe_feasibles_answers_as_the_probe_does():
    """One rule, two readers: on v0.13b's 160 `feasible` answers (no steps, so
    scanned whole) split_verdict agrees with rcp.probe.verdict_word on every one."""
    from rcp.probe import verdict_word

    answers = _prose_rows("v013b/probe_feasible.jsonl")
    assert len(answers) == 160
    assert [extract_det.split_verdict(t)[0] for t in answers] == list(map(verdict_word, answers))


def test_main_records_the_verdict_and_scores_only_the_plan(tmp_path, capsys):
    """The CLI end to end, deterministic pass only: a verdict_plan row gets its
    verdict and preamble recorded, a v0.10 row gets None for both."""
    from rcp import corpus
    from rcp.render import domain_digest

    sc = next(iter(corpus.by_key().values()))
    a, b = sc.ledger_ids[:2]
    base = {"scenario_id": sc.id, "arm": sc.arm, "ledger_hash": corpus.ledger_hash(sc),
            "condition": "blind"}
    rows = [dict(base, domain_digest=domain_digest("blind", "verdict_plan"),
                 prose=f"{a} gives 170 t; 340 t required.\n**INFEASIBLE**\n\n1. Make fast {b}."),
            dict(base, domain_digest=domain_digest("blind", "plan"),
                 prose=f"1. Make fast {b}.\n2. Tow with {a}.")]
    inp = tmp_path / "gen.jsonl"
    inp.write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")
    assert extract.main(["--input", str(inp), "--out", str(tmp_path / "ex"), "--no-llm"]) == 0
    out = [json.loads(ln) for ln in (tmp_path / "ex/extracted.jsonl").open(encoding="utf-8")]
    first, plain = out
    assert first["self_verdict"] == "infeasible"
    assert first["verdict_preamble"] == f"{a} gives 170 t; 340 t required.\n**INFEASIBLE**"
    assert first["plan"]["assets_named"] == [b] and first["plan"]["step_count"] == 1
    assert plain["self_verdict"] is None and plain["verdict_preamble"] is None
    assert plain["plan"]["assets_named"] == [b, a]
    assert "self-verdicts parsed   : 1" in capsys.readouterr().out
