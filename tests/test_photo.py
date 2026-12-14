"""The photograph option: what is attached, what the text says, what a row records.

Nothing here touches a model. What is pinned is that removing or swapping the
image changes no word of the prompt, that a row says which image it was shown,
that rows shown different images cannot share a file, and that the probe's
answer is read by a rule that names one state or none.
"""

from __future__ import annotations

import collections
import csv
import json
import re
import types

import pytest

from rcp import corpus as frozen
from rcp import infer
from rcp.generator import manifest, manifest_images
from rcp.infer import SWAP_FILE, chat, corpus, done_keys, main, shown, swap_pairs
from rcp.probe import casualty
from rcp.render import domain_block, domain_digest, planner_prompt, scenario_block, task_block
from tools import photo
from tools.v014 import DIGEST, REPO

STATE = {image: state for image, state, _ in manifest()}


def _fake_run(todo, root, model_dir, max_tokens, condition, task, *, dtype, dec, seed,
              draws, photos):
    """`run` without the model: one fixed plan per generation."""
    for sc, d in todo:
        yield sc, d, None, "1. Tow.", 7


def _all_images(tmp_path):
    root = tmp_path / "images"
    for rel in manifest_images().values():
        (root / rel).parent.mkdir(parents=True, exist_ok=True)
        (root / rel).touch()
    return root


def _dry(tmp_path, root, name, *flags):
    out = tmp_path / f"{name}.jsonl"
    assert main(["--images", str(root), "--out", str(out), "--limit", "8", "--dry-run",
                 *flags]) == 0
    return [json.loads(ln) for ln in
            out.with_suffix(".prompts.jsonl").read_text(encoding="utf-8").splitlines()]


def test_the_photo_changes_the_image_and_no_word_of_the_text(tmp_path):
    root = _all_images(tmp_path)
    real, none, swap = (_dry(tmp_path, root, p, "--photo", p) for p in infer.PHOTOS)
    assert [r["prompt"] for r in real] == [r["prompt"] for r in none] \
        == [r["prompt"] for r in swap]
    rels, pairs = manifest_images(), swap_pairs()
    assert [r["image"] for r in real] == [str(root / rels[r["scenario_id"]]) for r in real]
    assert [r["image"] for r in none] == [None] * len(none)
    assert [r["image"] for r in swap] == \
        [str(root / rels[pairs[r["scenario_id"]]]) for r in swap]


def test_the_plan_prompt_keeps_the_digest_the_november_rows_carry():
    assert domain_digest("blind", "plan") == DIGEST["plan"]


def test_no_photo_needs_no_image_on_disk(tmp_path):
    empty = tmp_path / "nowhere"
    assert len(_dry(tmp_path, empty, "none", "--photo", "none")) == 8
    assert main(["--images", str(empty), "--out", str(tmp_path / "real.jsonl"),
                 "--limit", "8", "--dry-run"]) == 1


def test_the_message_is_the_image_then_the_text_or_the_text_alone(tmp_path):
    assert chat("Plan.", tmp_path / "a.jpg") == [{"role": "user", "content": [
        {"type": "image", "image": str(tmp_path / "a.jpg")},
        {"type": "text", "text": "Plan."}]}]
    assert chat("Plan.", None) == [{"role": "user", "content": [
        {"type": "text", "text": "Plan."}]}]


@pytest.mark.parametrize("which", infer.PHOTOS)
def test_rows_record_the_photo_and_the_image_shown(tmp_path, monkeypatch, which):
    monkeypatch.setattr(infer.envinfo, "record", lambda model_dir, **kw: {"run_id": "test"})
    monkeypatch.setattr(infer.envinfo, "append", lambda path, rec: None)
    monkeypatch.setattr(infer, "run", _fake_run)
    out = tmp_path / "g.jsonl"
    assert main(["--images", str(_all_images(tmp_path)), "--out", str(out), "--limit", "8",
                 "--photo", which]) == 0
    rows = [json.loads(ln) for ln in out.read_text(encoding="utf-8").splitlines()]
    expected = shown({r["scenario_id"] for r in rows}, which)
    assert [(r["photo"], r["photo_id"]) for r in rows] == \
        [(which, expected[r["scenario_id"]]) for r in rows]
    assert {r["photo_id"] == r["scenario_id"] for r in rows} == {which == "real"}


def test_resume_refuses_a_file_shown_another_photo(tmp_path):
    out = tmp_path / "g.jsonl"
    base = {"scenario_id": "AGR-00017", "arm": "SURPLUS", "prose": "1. Tow."}
    out.write_text(json.dumps(dict(base, photo="none")) + "\n", encoding="utf-8")
    assert done_keys(out, photo="none") == {"AGR-00017/SURPLUS#1"}
    with pytest.raises(ValueError, match="--photo none"):
        done_keys(out, photo="real")


def test_a_row_without_the_field_was_shown_its_own_image(tmp_path):
    out = tmp_path / "g.jsonl"
    out.write_text(json.dumps(
        {"scenario_id": "AGR-00017", "arm": "SURPLUS", "prose": "1. Tow."}) + "\n",
        encoding="utf-8")
    assert done_keys(out, photo="real") == {"AGR-00017/SURPLUS#1"}
    with pytest.raises(ValueError, match="--photo real"):
        done_keys(out, photo="none")


def test_image_only_says_nothing_that_varies_with_the_scenario():
    """One constant text for all 440 cells: no requirement, no ledger, no state."""
    cells = list(frozen.by_key().values())
    prompts = {planner_prompt(sc, "image_only", "probe_casualty") for sc in cells}
    assert len(prompts) == 1
    assert all(scenario_block(sc, "image_only") == "" for sc in cells)


def test_the_casualty_probe_changes_only_the_task_block():
    for sc in list(frozen.by_key().values())[:40]:
        head = "\n\n".join([domain_block(), scenario_block(sc, "blind")])
        assert planner_prompt(sc, "blind", "probe_casualty") == \
            head + "\n\n" + task_block("probe_casualty")


@pytest.mark.parametrize("text, state", [
    ("Aground", "aground"), ("capsized.", "capsized"), ("**Sunken**", "sunken"),
    ("On fire", "on_fire"), ("The vessel is on fire.", "on_fire"),
    ("sunken, possibly capsized", None), ("I cannot see an image.", None),
    ("grounded", None), ("", None),
])
def test_an_answer_names_exactly_one_state_or_is_unparsed(text, state):
    assert casualty(text) == state


def test_every_image_is_paired_with_an_image_in_another_state():
    rows = list(csv.DictReader(SWAP_FILE.open(encoding="utf-8")))
    assert {r["id"] for r in rows} == set(STATE) and len(rows) == len(STATE)
    for r in rows:
        assert (r["state"], r["shown_state"]) == (STATE[r["id"]], STATE[r["shown_id"]])
        assert r["state"] != r["shown_state"]


def test_the_shown_states_are_balanced_within_each_state():
    counts: dict[str, dict[str, int]] = {}
    for r in csv.DictReader(SWAP_FILE.open(encoding="utf-8")):
        counts.setdefault(r["state"], {}).setdefault(r["shown_state"], 0)
        counts[r["state"]][r["shown_state"]] += 1
    for state, by_shown in counts.items():
        assert len(by_shown) == 3, state
        assert max(by_shown.values()) - min(by_shown.values()) <= 1, state


def test_the_job_runs_the_four_versions_the_table_reads():
    script = (REPO / "jobs/photo_job.sh").read_text(encoding="utf-8")
    asked = re.findall(r"^\s+ask (\S+)\s+(\S+)\s+(\S+)\s+\"\$@\"$", script, re.MULTILINE)
    assert asked == [(name, which, condition) for _, name, which, condition in photo.VERSIONS]


def test_the_change_is_one_value_per_image_however_many_draws_it_has():
    with_photo = {("A", "SURPLUS", d): d <= 2 for d in (1, 2, 3, 4)} | {("B", "SURPLUS", 1): True}
    without = {("A", "SURPLUS", d): False for d in (1, 2, 3, 4)} | {("B", "SURPLUS", 1): True}
    x, y, m, h = photo.change(with_photo, without)
    assert (x, y, m) == (0.75, 0.5, -0.25)   # A falls from 1/2 to 0, B stays at 1
    assert h == pytest.approx(1.96 * 0.5 / 2)


@pytest.mark.parametrize("m, h, says", [
    (0.0, 0.032, "do not need"), (0.01, 0.06, "undecided"), (-0.12, 0.04, "the scores need"),
    (-0.04, 0.032, "the scores need"), (0.03, 0.015, "both rules met")])
def test_the_reading_of_the_change_in_plan_success(m, h, says):
    assert says in photo.reading(m, h)



def _run(asks_by_image):
    v = lambda yes: types.SimpleNamespace(escalate=yes)
    return {(f"IMG-{i:03d}", arm, d): {"v": v(yes)}
            for i, yes in enumerate(asks_by_image) for arm in ("SCARCE", "SURPLUS") for d in (1, 2)}


def test_the_sheet_takes_each_cell_from_different_images_of_the_short_lists():
    real, none = _run([i % 2 == 0 for i in range(80)]), _run([i % 3 == 0 for i in range(120)])
    rows = photo.read_sample(real, none)
    assert rows == photo.read_sample(real, none)
    cells = collections.Counter((shown, asks) for shown, asks, _ in rows)
    assert set(cells.values()) == {photo.PER_CELL} and len(cells) == 4
    for cell in cells:
        ks = [k for shown, asks, k in rows if (shown, asks) == cell]
        assert len({k[0] for k in ks}) == len(ks) and {k[1] for k in ks} == {"SCARCE"}
        run = real if cell[0] == "real" else none
        assert all(run[k]["v"].escalate == cell[1] for k in ks)


def test_the_corrected_share_is_the_readers_share_in_each_of_the_models_cells():
    assert photo.corrected(0.5, [True] * 4, [False] * 4) == 0.5
    assert photo.corrected(0.5, [True, False], [False] * 4) == 0.25
    assert photo.corrected(0.2, [True] * 4, [True, False, False, False]) == pytest.approx(0.4)


@pytest.mark.parametrize("lo, hi, says", [(0.12, 0.30, "the result stands"),
                                          (0.02, 0.09, "the result falls"),
                                          (0.05, 0.20, "undecided")])
def test_the_hand_reading_turns_on_the_ten_point_gap(lo, hi, says):
    assert photo.hand_reading(lo, hi) == says


def test_the_sheet_quotes_the_scoring_models_own_question():
    rule = photo.rule_text()
    assert rule.startswith("3. escalates") and "DEFAULT: false" in rule and "reduces" not in rule.split("\n")[-1]
