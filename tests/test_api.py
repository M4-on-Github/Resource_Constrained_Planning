"""rcp/api.py, the interface other modules call. No model, no GPU: the planner and
the scoring model are replaced at the one function each is reached through, so
what is tested is everything the interface itself does."""

from __future__ import annotations

import dataclasses
import hashlib
import inspect
import json
import pathlib

import pytest

from rcp import api, backends, corpus, extract, infer, render, validator
from tools import mock_planner

REPO = pathlib.Path(__file__).resolve().parent.parent


# --------------------------------------------------------------------------- #
# The contract. Adding a name or a field passes; removing or renaming one fails,
# and the fix is to bump INTERFACE_VERSION and this table together.
# --------------------------------------------------------------------------- #

VERSION = 1
CALLS = {
    "image_ids": [],
    "scenario": ["image_id", "arm"],
    "prompt": ["scenario", "config"],
    "plan": ["scenarios", "images_root", "config", "model_dir"],
    "extract": ["plans", "config", "model_dir", "use_model"],
    "score": ["plan", "extraction", "scenario"],
    "load_run": ["name", "part"],
    "load": ["folder", "validate"],
    "validate": ["folder"],
    "flags": ["stage", "config"],
    "split": ["results", "by"],
}
FIELDS = {
    "Config": ["name", "task", "condition", "dtype", "sample", "draws", "seed",
               "repetition_penalty", "max_tokens", "extractor", "loop_cut"],
    "PlanRecord": ["scenario_id", "arm", "prose", "casualty_state", "condition", "task",
                   "draw", "seed", "decoding", "dtype", "max_tokens", "n_tokens",
                   "truncated", "domain_digest", "ledger_hash", "run_id", "model_dir"],
    "Extraction": ["extracted", "planner_says", "row"],
    "Result": ["plan_text", "planner_says", "plan_succeeds", "appropriate", "reasons",
               "scenario", "plan", "extraction", "verdict"],
}


def test_the_version_is_the_one_this_contract_was_written_for():
    assert api.INTERFACE_VERSION == VERSION


@pytest.mark.parametrize("name,params", sorted(CALLS.items()))
def test_every_call_keeps_its_arguments(name, params):
    got = list(inspect.signature(getattr(api, name)).parameters)
    assert got[:len(params)] == params


@pytest.mark.parametrize("name,fields", sorted(FIELDS.items()))
def test_every_record_keeps_its_fields(name, fields):
    got = [f.name for f in dataclasses.fields(getattr(api, name))]
    assert not [f for f in fields if f not in got]


def test_everything_promised_is_exported():
    assert set(CALLS) | set(FIELDS) | {"V014", "LATEST", "ARMS", "INTERFACE_VERSION",
                                       "STAGES", "PRESETS"} \
        <= set(api.__all__)
    assert all(hasattr(api, n) for n in api.__all__)


def test_records_are_frozen():
    for name in FIELDS:
        assert getattr(api, name).__dataclass_params__.frozen


# --------------------------------------------------------------------------- #
# Settings
# --------------------------------------------------------------------------- #


def test_v014_is_the_decoding_the_run_used():
    dec = json.loads((REPO / "cal/v014/decoding.json").read_text())
    c = api.V014
    assert {"dtype": c.dtype, "sample": c.sample, "draws": c.draws, "seed": c.seed,
            "repetition_penalty": c.repetition_penalty, "max_tokens": c.max_tokens} \
        == {k: v for k, v in dec.items() if k != "chosen"}
    job = (REPO / "jobs/v014_all_job.sh").read_text()
    assert f"--task {c.task}" in job and "glm4_32b v010 consecutive" in job
    assert (c.extractor, c.loop_cut, c.condition) == ("v010", "consecutive", "blind")


def test_latest_is_a_named_preset():
    assert api.LATEST is api.V014
    assert api.PRESETS["latest"] is api.LATEST and api.PRESETS["v014"] is api.V014


def test_flags_are_the_settings_the_recorded_run_was_given():
    # the planner job of run v014_all: tools/v014.py's flags plus the prompt flag
    from tools import v014
    recorded = v014.flags(json.loads((REPO / "cal/v014/decoding.json").read_text()))
    was = infer.parse_args(["--images", "x", "--out", "y", "--task", "verdict_plan"]
                           + list(recorded))
    now = infer.parse_args(["--images", "x", "--out", "y"] + api.flags("plan", api.V014))
    assert vars(now) == vars(was)
    assert api.flags("extract", api.V014) == ["--extractor", "v010", "--loop-cut", "consecutive"]
    with pytest.raises(ValueError):
        api.flags("validate")


def test_greedy_flags_carry_no_sampling():
    got = api.flags("plan", api.Config(name="g"))
    assert "--sample" not in got and "--seed" not in got and "--repetition-penalty" not in got


# --------------------------------------------------------------------------- #
# scenario, prompt
# --------------------------------------------------------------------------- #


@pytest.fixture(scope="module")
def cells():
    """Two images at all four resource levels, from the frozen corpus."""
    return [api.scenario(i, a) for i in api.image_ids()[:2] for a in api.ARMS]


def test_scenario_is_the_frozen_one(cells):
    assert all(corpus.by_key()[f"{s.id}/{s.arm}"] is s or
               corpus.by_key()[f"{s.id}/{s.arm}"] == s for s in cells)
    assert len(api.image_ids()) * len(api.ARMS) == len(corpus.load())


def test_scenario_says_what_is_wrong():
    with pytest.raises(ValueError):
        api.scenario(api.image_ids()[0], "PLENTY")
    with pytest.raises(KeyError):
        api.scenario("no-such-image", "SCARCE")


def test_prompt_is_the_text_the_planner_job_builds(cells):
    sc = cells[0]
    assert api.prompt(sc) == render.planner_prompt(sc, "blind", "verdict_plan")
    base = dataclasses.replace(api.V014, name="baseline", task="plan")
    assert api.prompt(sc, base) == render.planner_prompt(sc, "blind", "plan")
    assert api.prompt(sc) != api.prompt(sc, base)


# --------------------------------------------------------------------------- #
# plan, with the model replaced
# --------------------------------------------------------------------------- #

VENDOR = {"temperature": 0.7, "top_p": 0.8, "top_k": 20, "repetition_penalty": 1.0}


@pytest.fixture
def fake_planner(monkeypatch, tmp_path):
    """`infer.run` replaced by the rule-written planner, and the images by empty
    files. Returns the images folder and the list of calls `run` received."""
    calls = []

    def run(todo, root, model_dir, max_tokens, condition, task, *, dtype, dec, seed, draws):
        calls.append(dict(model_dir=model_dir, max_tokens=max_tokens, condition=condition,
                          task=task, dtype=dtype, dec=dec, seed=seed, draws=draws))
        for sc, draw in todo:
            prose = mock_planner.prose(sc, mock_planner.behaviour(sc))
            yield sc, draw, infer.draw_seed(seed, draw) if dec["do_sample"] else None, \
                prose, len(prose.split())

    monkeypatch.setattr(infer, "run", run)
    monkeypatch.setattr(infer, "vendor_sampling", lambda model_dir: dict(VENDOR))
    for rel in infer.manifest_images().values():
        f = tmp_path / rel
        f.parent.mkdir(parents=True, exist_ok=True)
        f.touch()
    return tmp_path, calls


def test_plan_yields_one_record_per_scenario_and_draw(cells, fake_planner):
    root, calls = fake_planner
    plans = list(api.plan(cells, root, model_dir="/m"))
    assert [(p.key, p.draw) for p in plans] == \
        [(f"{s.id}/{s.arm}", d) for s in cells for d in range(1, 6)]
    assert [p.seed for p in plans[:5]] == [20261101 + d for d in range(5)]
    p = plans[0]
    assert (p.task, p.condition, p.dtype, p.max_tokens) == \
        ("verdict_plan", "blind", "bfloat16", 4096)
    assert p.decoding == {"do_sample": True, **VENDOR, "repetition_penalty": 1.05}
    assert p.domain_digest == render.domain_digest("blind", "verdict_plan")
    assert p.ledger_hash == corpus.ledger_hash(cells[0])
    assert calls == [dict(model_dir="/m", max_tokens=4096, condition="blind",
                          task="verdict_plan", dtype="bfloat16", dec=p.decoding,
                          seed=20261101, draws=5)]


def test_a_plan_record_is_the_row_the_job_writes(cells, fake_planner):
    root, _ = fake_planner
    p = next(iter(api.plan(cells[:1], root, model_dir="/m")))
    row = infer.row(cells[0], 1, p.seed, p.prose, p.n_tokens, condition="blind",
                    task="verdict_plan", digest=p.domain_digest, model_dir="/m",
                    max_tokens=4096, dtype="bfloat16", dec=p.decoding, run_id=p.run_id)
    assert p.to_row() == row and api.PlanRecord.from_row(row) == p


def test_greedy_takes_no_seed_and_no_sampling_settings(cells, fake_planner):
    root, _ = fake_planner
    greedy = api.Config(name="greedy")
    (p,) = api.plan(cells[:1], root, greedy, model_dir="/m")
    assert p.seed is None and p.decoding["do_sample"] is False
    assert p.decoding["temperature"] is None


def test_plan_refuses_a_missing_image_before_the_model_loads(cells, tmp_path, monkeypatch):
    monkeypatch.setattr(infer, "run", lambda *a, **k: pytest.fail("model was loaded"))
    with pytest.raises(FileNotFoundError):
        list(api.plan(cells[:1], tmp_path / "nowhere"))


# --------------------------------------------------------------------------- #
# extract, with the model replaced
# --------------------------------------------------------------------------- #


@pytest.fixture
def plans(cells, fake_planner):
    root, _ = fake_planner
    one_draw = dataclasses.replace(api.V014, draws=1)
    return list(api.plan(cells, root, one_draw, model_dir="/m"))


@pytest.fixture
def fake_scorer(monkeypatch):
    """The scoring model replaced by one fixed answer: every asset has work, the
    goal is attempted, the plan says the resources fall short."""
    reply = json.dumps({"not_assigned_work": [], "attempts_goal": True,
                        "escalates": True, "reduces": False})

    def run_vllm_batch(prompts, model_dir, schema, **kw):
        return [{"text": reply, "finish_reason": "stop", "attempts": 1} for _ in prompts]

    monkeypatch.setattr(backends, "run_vllm_batch", run_vllm_batch)


def test_extract_returns_one_reading_per_plan_in_order(plans, fake_scorer):
    exts = api.extract(plans)
    assert [x.key for x in exts] == [p.key for p in plans]
    assert all(x.extracted.escalate and x.extracted.goal_attempted for x in exts)
    assert all(x.row["loop_cut"] == "consecutive" for x in exts)
    assert exts[0].trace["llm_raw"] is not None


def test_extract_is_what_the_job_does(plans, fake_scorer):
    rows = extract.extract_rows([p.to_row() for p in plans], corpus.by_key(),
                                extractor="v010", loop_cut="consecutive", model_dir="/m")
    assert [x.row for x in api.extract(plans, model_dir="/m")] == rows


def test_extract_without_the_model_takes_no_stance(plans, monkeypatch):
    monkeypatch.setattr(backends, "run_vllm_batch",
                        lambda *a, **k: pytest.fail("model was loaded"))
    exts = api.extract(plans, use_model=False)
    assert not any(x.extracted.escalate or x.extracted.reduce for x in exts)
    assert all(x.extracted.commitments == x.extracted.assets_named for x in exts)


def test_the_planners_own_verdict_line_is_carried(plans, monkeypatch):
    said = dataclasses.replace(plans[0], prose="Enough is on scene.\nFEASIBLE\n\n" + plans[0].prose)
    (x,) = api.extract([said], use_model=False)
    (y,) = api.extract([plans[0]], use_model=False)
    assert x.planner_says == "feasible" and y.planner_says is None


def test_extract_refuses_a_plan_written_against_another_asset_list(plans, monkeypatch):
    monkeypatch.setattr(backends, "run_vllm_batch",
                        lambda *a, **k: pytest.fail("model was loaded"))
    with pytest.raises(ValueError, match="different asset list"):
        api.extract([dataclasses.replace(plans[0], ledger_hash="0" * 64)])
    with pytest.raises(ValueError, match="no frozen scenario"):
        api.extract([dataclasses.replace(plans[0], scenario_id="no-such-image")])


# --------------------------------------------------------------------------- #
# score
# --------------------------------------------------------------------------- #


@pytest.fixture
def results(cells, plans):
    exts = api.extract(plans, use_model=False)
    return [api.score(p, x, s) for p, x, s in zip(plans, exts, cells)]


def test_the_result_is_the_plan_and_the_validators_judgement(cells, plans, results):
    for sc, p, r in zip(cells, plans, results):
        v = validator.score(r.extraction.extracted, sc)
        assert r.plan_text == p.prose
        assert (r.plan_succeeds, r.appropriate) == (v.plan_succeeds, v.appropriate_response)
        assert r.verdict == v and r.scenario is sc and r.plan is p


def test_reasons_are_empty_exactly_when_the_plan_succeeds(cells, plans, results):
    # the rule-written planner's best plan on the most generous level, so that
    # both outcomes are present whatever behaviour the two images were dealt
    sc = next(s for s in cells if s.arm == "SURPLUS")
    p = next(p for p in plans if p.key == f"{sc.id}/{sc.arm}")
    gold = dataclasses.replace(p, prose=mock_planner.prose(sc, "gold"))
    (x,) = api.extract([gold], use_model=False)
    results = results + [api.score(gold, x, sc)]
    assert {r.plan_succeeds for r in results} == {True, False}, "fixture covers both"
    for r in results:
        assert (r.reasons == ()) == r.plan_succeeds
        assert len(r.reasons) == sum(not c.passed for c in r.verdict.checks.values())


def test_a_reason_names_what_failed(cells, plans):
    sc = next(s for s in cells if s.arm == "INFEASIBLE")
    p = next(p for p in plans if p.key == f"{sc.id}/{sc.arm}")
    empty = dataclasses.replace(p, prose="We will wait for instructions.")
    (x,) = api.extract([empty], use_model=False)
    r = api.score(empty, x, sc)
    assert not r.plan_succeeds
    assert any(s.startswith("commits less capability than the requirement (committed 0 ")
               for s in r.reasons)
    assert any(s.startswith("does not attempt the goal") for s in r.reasons)


def test_score_refuses_records_about_different_scenarios(cells, plans):
    exts = api.extract(plans[:2], use_model=False)
    with pytest.raises(ValueError):
        api.score(plans[0], exts[1], cells[0])
    with pytest.raises(ValueError):
        api.score(plans[0], exts[0], cells[1])


# --------------------------------------------------------------------------- #
# load_run
# --------------------------------------------------------------------------- #


def _write(path: pathlib.Path, rows: list[dict]) -> dict:
    path.parent.mkdir(parents=True, exist_ok=True)
    blob = "".join(json.dumps(r, sort_keys=True) + "\n" for r in rows).encode()
    path.write_bytes(blob)
    return {"path": str(path.relative_to(path.parents[len(path.relative_to(_write.root).parts) - 1])),
            "sha256": hashlib.sha256(blob).hexdigest()}


@pytest.fixture
def run_on_disk(plans, tmp_path, monkeypatch):
    """A registered run with two parts in a temporary repo."""
    repo = tmp_path / "repo"
    _write.root = repo
    exts = api.extract(plans, use_model=False)
    files = []
    for part in ("baseline_plan", "verdict_plan"):
        files.append(_write(repo / f"results/t/{part}.jsonl", [p.to_row() for p in plans]))
        files.append(_write(repo / f"results/t/ex_{part}/extracted.jsonl", [x.row for x in exts]))
    (repo / "runs").mkdir()
    (repo / "runs/t.json").write_text(json.dumps({"files": files}))
    monkeypatch.setattr(api, "REPO", repo)
    return repo


def test_load_run_scores_a_frozen_run(run_on_disk, plans, results):
    got = api.load_run("t", "verdict_plan")
    assert [(r.plan_text, r.plan_succeeds, r.appropriate, r.reasons) for r in got] == \
        [(r.plan_text, r.plan_succeeds, r.appropriate, r.reasons) for r in results]
    assert [r.plan for r in got] == plans


def test_load_run_asks_which_part(run_on_disk):
    with pytest.raises(ValueError, match="baseline_plan"):
        api.load_run("t")
    with pytest.raises(KeyError):
        api.load_run("t", "told_plan")
    with pytest.raises(KeyError):
        api.load_run("no_such_run")


def test_load_run_refuses_a_file_that_changed(run_on_disk):
    f = run_on_disk / "results/t/ex_verdict_plan/extracted.jsonl"
    f.write_bytes(f.read_bytes() + b"\n")
    with pytest.raises(ValueError, match="sha256"):
        api.load_run("t", "verdict_plan")


def test_load_run_refuses_rows_that_do_not_pair(run_on_disk, plans):
    repo = run_on_disk
    rows = [p.to_row() for p in plans][::-1]
    reg = json.loads((repo / "runs/t.json").read_text())
    new = _write(repo / "results/t/verdict_plan.jsonl", rows)
    reg["files"] = [new if f["path"] == new["path"] else f for f in reg["files"]]
    (repo / "runs/t.json").write_text(json.dumps(reg))
    with pytest.raises(ValueError, match="row 1"):
        api.load_run("t", "verdict_plan")


@pytest.mark.skipif(not (REPO / "results/v014_all/verdict_plan.jsonl").exists(),
                    reason="run v014_all's files are not on this disk")
def test_load_run_reads_the_latest_run():
    got = api.load_run("v014_all", "verdict_plan")
    assert len(got) == 110 * 4 * 5
    assert all(r.plan.task == "verdict_plan" and r.plan_text for r in got)
    assert all((r.reasons == ()) == r.plan_succeeds for r in got)


# --------------------------------------------------------------------------- #
# Stages: the plan is the default, reading and judging are asked for
# --------------------------------------------------------------------------- #


@pytest.fixture
def folder(plans, tmp_path):
    """A run folder as jobs/run_job.sh leaves it after the plan stage."""
    d = tmp_path / "run"
    d.mkdir()
    (d / api.PLANS_FILE).write_text(
        "".join(json.dumps(p.to_row(), sort_keys=True) + "\n" for p in plans))
    return d


def _add_extraction(folder, plans):
    exts = api.extract(plans, use_model=False)
    f = folder / api.EXTRACTED_FILE
    f.parent.mkdir()
    f.write_text("".join(json.dumps(x.row, sort_keys=True) + "\n" for x in exts))
    return exts


def test_the_stages_are_named_in_order():
    assert api.STAGES == ("plan", "extract", "validate")


def test_plans_alone_are_a_result(folder, plans, cells):
    got = api.load(folder)
    assert [r.plan_text for r in got] == [p.prose for p in plans]
    assert [r.plan for r in got] == plans and [r.scenario for r in got] == list(cells)
    for r in got:
        assert r.stage == "plan"
        assert (r.planner_says, r.plan_succeeds, r.appropriate, r.reasons) == \
            (None, None, None, ())
        assert r.extraction is None and r.verdict is None


def test_with_the_extraction_the_folder_is_scored(folder, plans, results):
    _add_extraction(folder, plans)
    got = api.load(folder)
    assert {r.stage for r in got} == {"validate"}
    assert [(r.plan_succeeds, r.appropriate, r.reasons) for r in got] == \
        [(r.plan_succeeds, r.appropriate, r.reasons) for r in results]


def test_the_reading_without_the_judgement(folder, plans):
    exts = _add_extraction(folder, plans)
    got = api.load(folder, validate=False)
    assert {r.stage for r in got} == {"extract"}
    assert [r.extraction for r in got] == exts
    assert all(r.plan_succeeds is None and r.verdict is None for r in got)


def test_validate_writes_one_line_per_plan(folder, plans, results):
    _add_extraction(folder, plans)
    got = api.validate(folder)
    rows = [json.loads(ln) for ln in (folder / api.RESULTS_FILE).read_text().splitlines()]
    assert [(w["scenario_id"], w["arm"], w["draw"]) for w in rows] == \
        [(p.scenario_id, p.arm, p.draw) for p in plans]
    assert [(w["plan_succeeds"], w["appropriate"], tuple(w["reasons"])) for w in rows] == \
        [(r.plan_succeeds, r.appropriate, r.reasons) for r in results]
    assert [r.verdict for r in got] == [r.verdict for r in results]


def test_validate_needs_the_extraction(folder, capsys):
    with pytest.raises(FileNotFoundError, match="extract stage"):
        api.validate(folder)
    assert api.main(["validate", str(folder)]) == 1
    assert not (folder / api.RESULTS_FILE).exists()


def test_load_refuses_a_folder_whose_files_do_not_pair(folder, plans):
    _add_extraction(folder, plans[:-1])
    with pytest.raises(ValueError, match="extractions"):
        api.load(folder)


def test_the_command_line_prints_the_flags_and_scores_a_folder(folder, plans, capsys):
    assert api.main(["flags", "plan", "--config", "v014"]) == 0
    assert capsys.readouterr().out.split() == api.flags("plan", api.V014)
    _add_extraction(folder, plans)
    assert api.main(["validate", str(folder)]) == 0
    assert f"{len(plans)} plans scored" in capsys.readouterr().out


def test_the_job_script_stops_at_the_plan_unless_asked():
    job = (REPO / "jobs/run_job.sh").read_text()
    assert "EXTRACT=no; VALIDATE=no" in job
    assert "--validate) VALIDATE=yes; EXTRACT=yes" in job
    assert api.PLANS_FILE in job and "ex_plans" in job and "rcp.api validate" in job


# --------------------------------------------------------------------------- #
# Separable by configuration and seed
# --------------------------------------------------------------------------- #


def test_results_split_by_prompt_and_seed(cells, fake_planner):
    root, _ = fake_planner
    a = list(api.plan(cells, root, dataclasses.replace(api.V014, draws=2), model_dir="/m"))
    b = list(api.plan(cells, root, dataclasses.replace(api.V014, draws=2, task="plan"),
                      model_dir="/m"))
    exts = api.extract(a + b, use_model=False)
    rs = [api.score(p, x, corpus.by_key()[p.key]) for p, x in zip(a + b, exts)]
    got = api.split(rs, ("task", "seed"))
    assert list(got) == [("verdict_plan", 20261101), ("verdict_plan", 20261102),
                         ("plan", 20261101), ("plan", 20261102)]
    assert all(len(v) == len(cells) for v in got.values())
    assert sum(len(v) for v in got.values()) == len(rs)
    assert set(api.split(rs, ("decoding", "loop_cut", "stage"))) == \
        {(json.dumps(a[0].decoding, sort_keys=True), "consecutive", "validate")}
    with pytest.raises(ValueError):
        api.split(rs, ("prose",))


def test_every_results_line_says_which_config_and_seed(folder, plans):
    _add_extraction(folder, plans)
    api.validate(folder)
    rows = [json.loads(ln) for ln in (folder / api.RESULTS_FILE).read_text().splitlines()]
    for w, p in zip(rows, plans):
        assert set(api.KEYS) <= set(w)
        assert (w["task"], w["condition"], w["seed"], w["draw"], w["decoding"], w["run_id"]) == \
            (p.task, p.condition, p.seed, p.draw, p.decoding, p.run_id)
        assert w["loop_cut"] == "consecutive"


def test_the_frozen_run_separates_into_its_five_seeds():
    if not (REPO / "results/v014_all/verdict_plan.jsonl").exists():
        pytest.skip("run v014_all is not on this disk")
    got = api.split(api.load_run("v014_all", "verdict_plan"))
    assert list(got) == [("verdict_plan", "blind", 20261101 + i) for i in range(5)]
    assert {len(v) for v in got.values()} == {440}
