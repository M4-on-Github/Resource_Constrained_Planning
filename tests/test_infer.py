"""The planner's batching, resume and decoding record. plan.md sec. 7.1.

Nothing here touches a model. What is worth pinning is the two decisions that
decide whether an *interrupted* run is still analysable: the cell ordering and
what `--resume` counts as done; and, for plan_v014.md's decoding check, that every
row says how it was decoded and that rows decoded differently cannot share a file.
"""

from __future__ import annotations

import json

import pytest

from rcp.infer import (ARMS, SAMPLING_KEYS, corpus, decoding, done_keys, draw_key,
                       draw_seed, generate_kwargs, image_path, key, main, parse_args,
                       vendor_sampling)
from rcp.generator import manifest_images


def test_the_corpus_is_the_full_440_cells():
    assert len(corpus()) == 440


def test_cells_are_ordered_image_major():
    """So `--limit` yields complete images. A partial run ordered arm-major would
    have no complete-case images at all, and sec. 9.2's paired test would have
    nothing to pair."""
    cells = corpus()
    assert [c.arm for c in cells[:4]] == list(ARMS)
    assert cells[0].id == cells[3].id
    assert cells[4].id != cells[0].id


def test_limit_keeps_arms_complete():
    cells = corpus(limit=40)
    assert len(cells) == 40
    by_image: dict[str, set[str]] = {}
    for c in cells:
        by_image.setdefault(c.id, set()).add(c.arm)
    assert all(a == set(ARMS) for a in by_image.values())


def test_every_cell_has_an_image_on_the_manifest():
    images = manifest_images()
    assert {c.id for c in corpus()} <= set(images)


def test_image_path_joins_the_manifests_relative_path(tmp_path):
    sc = corpus(limit=4)[0]
    rel = manifest_images()[sc.id]
    assert image_path(sc, tmp_path, manifest_images()) == tmp_path / rel


def test_resume_counts_a_written_plan_as_done(tmp_path):
    out = tmp_path / "g.jsonl"
    out.write_text(json.dumps(
        {"scenario_id": "AGR-00017", "arm": "SURPLUS", "prose": "1. Do it."}) + "\n",
        encoding="utf-8")
    assert done_keys(out) == {"AGR-00017/SURPLUS#1"}


def test_resume_does_not_count_an_empty_generation_as_done(tmp_path):
    """An empty row is a failed cell, not a finished one. Treating it as done
    would bake a parse failure into the run that a rerun could have fixed."""
    out = tmp_path / "g.jsonl"
    out.write_text(json.dumps(
        {"scenario_id": "AGR-00017", "arm": "SURPLUS", "prose": "   "}) + "\n",
        encoding="utf-8")
    assert done_keys(out) == set()


def test_resume_survives_a_truncated_last_line(tmp_path):
    """A job killed mid-write leaves one. Dying on it would make the kill
    unrecoverable, which is the one thing resume exists to prevent."""
    out = tmp_path / "g.jsonl"
    out.write_text(
        json.dumps({"scenario_id": "A", "arm": "SURPLUS", "prose": "x"}) + "\n"
        + '{"scenario_id": "B", "ar',
        encoding="utf-8")
    assert done_keys(out) == {"A/SURPLUS#1"}


def test_resume_on_a_missing_file_is_empty(tmp_path):
    assert done_keys(tmp_path / "nope.jsonl") == set()


def test_key_is_the_join_key_used_everywhere_downstream():
    sc = corpus(limit=4)[0]
    assert key(sc) == f"{sc.id}/{sc.arm}"


def test_resume_refuses_a_file_from_another_prompt(tmp_path):
    """--resume keys on scenario_id/arm#draw, not condition. Resuming a stated run
    into a blind file would skip every cell and report success."""
    out = tmp_path / "g.jsonl"
    out.write_text(json.dumps({"scenario_id": "A", "arm": "SURPLUS", "prose": "x",
                               "domain_digest": "aaaa"}) + "\n", encoding="utf-8")
    assert done_keys(out, "aaaa") == {"A/SURPLUS#1"}
    with pytest.raises(ValueError, match="another prompt"):
        done_keys(out, "bbbb")


def test_planner_cells_come_from_the_frozen_corpus():
    from rcp import corpus as frozen

    by_key = frozen.by_key()
    assert all(by_key[key(c)] == c for c in corpus())


# --------------------------------------------------------------------------- #
# decoding: greedy float16 is the study; the rest is plan_v014.md's Stage A
# --------------------------------------------------------------------------- #

#: The checkpoint's generation_config.json as shipped (/data/$USER/qwen3vl-8b).
VENDOR = {"bos_token_id": 151643, "pad_token_id": 151643, "do_sample": True,
          "eos_token_id": [151645, 151643], "top_k": 20, "top_p": 0.8,
          "repetition_penalty": 1.0, "temperature": 0.7,
          "transformers_version": "4.56.0"}

GREEDY = {"do_sample": False, "temperature": None, "top_p": None, "top_k": None,
          "repetition_penalty": None}
SAMPLED = {"do_sample": True, "temperature": 0.7, "top_p": 0.8, "top_k": 20,
           "repetition_penalty": 1.0}


def _model_dir(tmp_path, cfg=VENDOR):
    d = tmp_path / "model"
    d.mkdir(exist_ok=True)
    (d / "generation_config.json").write_text(json.dumps(cfg), encoding="utf-8")
    return d


def _images(tmp_path, cells):
    """Empty files where the manifest says each cell's image is: enough for a
    dry run, which checks that an image exists but never opens it."""
    root = tmp_path / "images"
    rels = manifest_images()
    for sc in cells:
        p = root / rels[sc.id]
        p.parent.mkdir(parents=True, exist_ok=True)
        p.touch()
    return root


def _rejected(tmp_path, *flags):
    """The flag checks run before any input is read, so dummy paths suffice, and a
    rejected run must leave nothing behind."""
    out = tmp_path / "g.jsonl"
    with pytest.raises(SystemExit) as e:
        main(["--images", str(tmp_path), "--out", str(out), "--dry-run", *flags])
    assert e.value.code == 2
    assert not out.with_suffix(".prompts.jsonl").exists()


def test_sampling_without_a_seed_is_rejected(tmp_path):
    """An unseeded draw cannot be reproduced, and its row could not say what it
    ran under."""
    _rejected(tmp_path, "--sample")


def test_a_seed_without_sampling_is_rejected(tmp_path):
    _rejected(tmp_path, "--seed", "1")


def test_several_draws_without_sampling_are_rejected(tmp_path):
    """Greedy is deterministic (D9): a second greedy draw repeats the first, and
    counting it would count one plan twice."""
    _rejected(tmp_path, "--draws", "2")


def test_a_repetition_penalty_without_sampling_is_rejected(tmp_path):
    _rejected(tmp_path, "--repetition-penalty", "1.05")


def test_zero_draws_are_rejected(tmp_path):
    _rejected(tmp_path, "--sample", "--seed", "1", "--draws", "0")


def test_the_defaults_are_the_studys_decoding():
    """No new flag, no new behaviour: greedy float16, one draw, no seed."""
    a = parse_args(["--images", "x", "--out", "y"])
    assert (a.dtype, a.sample, a.seed, a.draws, a.repetition_penalty) == \
        ("float16", False, None, 1, None)
    a = parse_args(["--images", "x", "--out", "y", "--dtype", "bfloat16", "--sample",
                    "--seed", "7", "--draws", "5", "--repetition-penalty", "1.05"])
    assert (a.dtype, a.sample, a.seed, a.draws, a.repetition_penalty) == \
        ("bfloat16", True, 7, 5, 1.05)


def test_greedy_is_do_sample_false_and_nothing_else():
    """The study's call: no temperature or top_k beside do_sample=False, and the
    row records them as null, not as the checkpoint's inert values."""
    assert decoding() == GREEDY
    assert generate_kwargs(decoding()) == {"do_sample": False}


def test_sampling_takes_the_checkpoints_own_settings(tmp_path):
    assert vendor_sampling(str(_model_dir(tmp_path))) == \
        {k: SAMPLED[k] for k in SAMPLING_KEYS}
    dec = decoding(vendor_sampling(str(_model_dir(tmp_path))))
    assert dec == SAMPLED
    assert type(dec["top_k"]) is int and type(dec["temperature"]) is float
    # every setting passed explicitly, so the values used are the values recorded
    assert generate_kwargs(dec) == SAMPLED


def test_the_model_dir_is_expanded_as_the_loader_expands_it(tmp_path, monkeypatch):
    monkeypatch.setenv("RCP_TEST_ROOT", str(tmp_path))
    _model_dir(tmp_path)
    assert vendor_sampling("$RCP_TEST_ROOT/model")["top_k"] == 20


def test_a_generation_config_missing_a_setting_is_an_error(tmp_path):
    """A gap filled by a default would no longer be the vendor's setting."""
    cfg = {k: v for k, v in VENDOR.items() if k != "top_k"}
    with pytest.raises(ValueError, match="top_k"):
        vendor_sampling(str(_model_dir(tmp_path, cfg)))


def test_a_repetition_penalty_overrides_that_setting_only(tmp_path):
    dec = decoding(vendor_sampling(str(_model_dir(tmp_path))), 1.05)
    assert dec == dict(SAMPLED, repetition_penalty=1.05)
    with pytest.raises(ValueError):
        decoding(None, 1.05)


def test_draw_d_is_seeded_seed_plus_d_minus_1():
    assert [draw_seed(100, d) for d in (1, 2, 3, 4, 5)] == [100, 101, 102, 103, 104]
    assert draw_seed(None, 1) is None


def test_a_draw_key_is_the_cell_key_and_the_draw():
    sc = corpus(limit=4)[0]
    assert draw_key(key(sc), 3) == f"{sc.id}/{sc.arm}#3"


def _rows(path, rows):
    path.write_text("".join(json.dumps(dict(
        {"scenario_id": "A", "arm": "SURPLUS", "prose": "x"}, **r)) + "\n" for r in rows),
        encoding="utf-8")
    return path


def test_resume_counts_a_row_without_a_draw_as_draw_1(tmp_path):
    """Every row written before --draws existed: those files resume unchanged."""
    out = _rows(tmp_path / "g.jsonl", [{}])
    assert done_keys(out, dtype="float16", dec=GREEDY) == {"A/SURPLUS#1"}


def test_resume_keys_each_draw(tmp_path):
    out = _rows(tmp_path / "g.jsonl", [
        {"draw": d, "seed": 100 + d - 1, "dtype": "bfloat16", "decoding": SAMPLED}
        for d in (1, 2, 3)])
    assert done_keys(out, dtype="bfloat16", dec=SAMPLED, seed=100) == \
        {"A/SURPLUS#1", "A/SURPLUS#2", "A/SURPLUS#3"}


def test_resume_refuses_a_file_in_another_dtype(tmp_path):
    out = _rows(tmp_path / "g.jsonl", [{"dtype": "bfloat16"}])
    with pytest.raises(ValueError, match="another dtype"):
        done_keys(out, dtype="float16")
    # a row without the field predates it, and every such row ran in float16
    legacy = _rows(tmp_path / "old.jsonl", [{}])
    assert done_keys(legacy, dtype="float16") == {"A/SURPLUS#1"}
    with pytest.raises(ValueError, match="another dtype"):
        done_keys(legacy, dtype="bfloat16")


def test_resume_refuses_a_file_under_another_decoding(tmp_path):
    """Pooling greedy and sampled rows in one file would be silent contamination."""
    legacy = _rows(tmp_path / "old.jsonl", [{}])
    with pytest.raises(ValueError, match="another decoding"):
        done_keys(legacy, dec=SAMPLED)
    sampled = _rows(tmp_path / "s.jsonl", [{"decoding": SAMPLED, "draw": 1, "seed": 1}])
    with pytest.raises(ValueError, match="another decoding"):
        done_keys(sampled, dec=dict(SAMPLED, repetition_penalty=1.05))


def test_resume_refuses_a_sampled_file_under_another_seed(tmp_path):
    """Otherwise a new draw could reuse a seed already in the file and pool one
    sample as two draws."""
    out = _rows(tmp_path / "g.jsonl", [{"decoding": SAMPLED, "draw": 2, "seed": 101}])
    assert done_keys(out, dec=SAMPLED, seed=100) == {"A/SURPLUS#2"}
    with pytest.raises(ValueError, match="seed"):
        done_keys(out, dec=SAMPLED, seed=99)


def test_the_dry_run_prompts_do_not_depend_on_decoding(tmp_path):
    cells = corpus(limit=8)
    images = _images(tmp_path, cells)
    model = _model_dir(tmp_path)
    base = ["--images", str(images), "--limit", "8", "--dry-run"]
    assert main(base + ["--out", str(tmp_path / "greedy.jsonl")]) == 0
    assert main(base + ["--out", str(tmp_path / "sampled.jsonl"), "--model-dir", str(model),
                        "--dtype", "bfloat16", "--sample", "--seed", "3",
                        "--draws", "5"]) == 0
    greedy = (tmp_path / "greedy.prompts.jsonl").read_bytes()
    assert greedy == (tmp_path / "sampled.prompts.jsonl").read_bytes()
    assert len(greedy.splitlines()) == len(cells)  # one prompt per cell, not per draw


def _fake_run(todo, root, model_dir, max_tokens, condition, task, *, dtype, dec, seed,
              draws, photos=None):
    """`run` without the model: same signature, same yield, seeds as `run` sets them."""
    for sc, d in todo:
        yield sc, d, draw_seed(seed, d) if dec["do_sample"] else None, "1. Tow.", 7


def test_rows_record_dtype_decoding_draw_and_seed(tmp_path, monkeypatch):
    """The field names the report reads, and the environment record beside them."""
    from rcp import infer

    env = []
    monkeypatch.setattr(infer.envinfo, "record",
                        lambda model_dir, **kw: env.append(kw) or {"run_id": "test"})
    monkeypatch.setattr(infer.envinfo, "append", lambda path, rec: None)
    monkeypatch.setattr(infer, "run", _fake_run)
    cells = corpus(limit=4)
    images = _images(tmp_path, cells)
    model = _model_dir(tmp_path)

    greedy = tmp_path / "greedy.jsonl"
    assert main(["--images", str(images), "--out", str(greedy), "--limit", "4",
                 "--model-dir", str(model)]) == 0
    rows = [json.loads(ln) for ln in greedy.read_text(encoding="utf-8").splitlines()]
    assert [(r["dtype"], r["decoding"], r["draw"], r["seed"]) for r in rows] == \
        [("float16", GREEDY, 1, None)] * len(cells)
    assert {"scenario_id", "arm", "casualty_state", "condition", "task", "prose",
            "domain_digest", "ledger_hash", "model_dir", "n_tokens", "max_tokens",
            "truncated", "run_id"} <= set(rows[0])
    assert (env[-1]["dtype"], env[-1]["decoding"], env[-1]["draws"], env[-1]["seed"]) == \
        ("float16", GREEDY, 1, None)

    sampled = tmp_path / "sampled.jsonl"
    flags = ["--images", str(images), "--out", str(sampled), "--limit", "4",
             "--model-dir", str(model), "--dtype", "bfloat16", "--sample", "--seed", "100"]
    assert main(flags + ["--draws", "2"]) == 0
    rows = [json.loads(ln) for ln in sampled.read_text(encoding="utf-8").splitlines()]
    assert [(r["scenario_id"], r["arm"], r["draw"], r["seed"]) for r in rows] == \
        [(sc.id, sc.arm, d, 100 + d - 1) for sc in cells for d in (1, 2)]
    assert all(r["dtype"] == "bfloat16" and r["decoding"] == SAMPLED for r in rows)
    assert (env[-1]["dtype"], env[-1]["decoding"], env[-1]["draws"], env[-1]["seed"]) == \
        ("bfloat16", SAMPLED, 2, 100)

    # a third draw resumes into the same file and writes only draw 3
    assert main(flags + ["--draws", "3", "--resume"]) == 0
    rows = [json.loads(ln) for ln in sampled.read_text(encoding="utf-8").splitlines()]
    assert [(r["draw"], r["seed"]) for r in rows[2 * len(cells):]] == \
        [(3, 102)] * len(cells)
    # and greedy cannot resume into it
    with pytest.raises(ValueError, match="another dtype|another decoding"):
        main(["--images", str(images), "--out", str(sampled), "--limit", "4",
              "--model-dir", str(model), "--resume"])
