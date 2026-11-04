"""plan_v014.md: Stage A's reading of the prose and its decision rule, the flags
decoding.json maps to, Stage B's verdicts and halt checks, the extraction join,
and the label sheet. tools/v014.py."""

from __future__ import annotations

import ast
import csv
import json
import pathlib

import pytest

from rcp import infer
from rcp.extract_det import split_verdict, word_count
from rcp.probe import VERDICT_LINE
from rcp.render import domain_digest
from rcp.report import ARMS as REPORT_ARMS
from tools import v014
from tools.probe_gap import scored_text
from tools.v014 import (ARMS, CAL, CANDIDATES, CONDITIONS, DIGEST, SETTINGS, acts_verdict,
                        build_decode, choose, classify, cost_verdict, decode_problems,
                        decoding_json, dev_images, flags, gen_problems, join, paired,
                        sheet_entry, sheet_files, standing, trimmed)

REPO = pathlib.Path(__file__).resolve().parent.parent

STEPS = "1. Mobilise TUG-001 to the casualty.\n2. Pump out No. 2 hold with PMP-003.\n"
REPEAT = STEPS + "3. Pump out No. 2 hold with PMP-003.\n4. Pump out No. 2 hold with PMP-003."
VERDICT = "On scene by the deadline: 170 t of bollard pull against 340 t required.\nINFEASIBLE\n\n"


def test_ids_are_the_track_e_split():
    split = list(csv.DictReader(v014.SPLIT.open(encoding="utf-8")))
    dev = (CAL / "dev_ids.txt").read_text(encoding="utf-8").split()
    test = (CAL / "test_ids.txt").read_text(encoding="utf-8").split()
    assert dev == sorted(r["id"] for r in split if r["split"] == "dev") == dev_images()
    assert test == sorted(r["id"] for r in split if r["split"] == "test") == v014.test_images()
    assert (len(dev), len(test)) == (40, 70)
    assert not set(dev) & set(test) and set(dev) | set(test) == {r["id"] for r in split}


def test_constants_written_out_agree_with_the_study():
    assert ARMS == REPORT_ARMS
    for task, d in DIGEST.items():
        assert domain_digest("blind", task) == d


# --------------------------------------------------------------------------- #
# Stage A
# --------------------------------------------------------------------------- #


@pytest.mark.parametrize("prose,truncated,want", [
    (REPEAT, True, "loop"),             # D9's loop: a repeated step, run to the cap
    (REPEAT, False, "cut_uncapped"),    # a repeat in a plan that stopped: the cut over-fires
    (STEPS + "3. Refloat on the evening tide.", True, "long"),
    ("", False, "empty"),
    (STEPS, False, None),
])
def test_stage_a_reads_loops_cuts_and_long_plans_from_the_prose(prose, truncated, want):
    got = classify(prose, truncated)
    assert {k for k in ("loop", "cut_uncapped", "long", "empty") if got[k]} == (
        {want} if want else set())


def test_stage_a_counts_the_plan_after_extractions_cuts():
    got = classify(VERDICT + REPEAT, True)
    assert got["loop"] and got["steps"] == 2
    assert got["words"] == word_count(STEPS) == word_count(scored_text(VERDICT + REPEAT))
    assert trimmed(VERDICT + REPEAT) == (STEPS.rstrip(), 2)


@pytest.mark.parametrize("rates,want", [
    # the cheapest that meets the rule wins, not the best
    ({"G-bf16": (0.05, 0.0), "S-bf16": (0.0, 0.0)}, ("G-bf16", True)),
    # the bars are inclusive, at the rates 40 and 200 generations can give
    ({"G-bf16": (4 / 40, 1 / 40), "S-bf16": (0.0, 0.0)}, ("G-bf16", True)),
    ({"G-bf16": (0.30, 0.0), "S-bf16": (20 / 200, 5 / 200)}, ("S-bf16", True)),
    ({"G-bf16": (0.0, 2 / 40), "S-bf16": (0.02, 0.0)}, ("S-bf16", True)),     # greedy runs long
    ({"G-bf16": (0.30, 0.0), "S-bf16": (21 / 200, 0.0)}, (None, False)),      # A2 still to run
    ({"G-bf16": (0.30, 0.0), "S-bf16": (0.15, 0.0), "S-bf16-rp": (0.05, 0.0)},
     ("S-bf16-rp", True)),                                                     # the A2 path
    ({"G-bf16": (0.30, 0.0), "S-bf16": (0.12, 0.0), "S-bf16-rp": (0.15, 0.0)},
     ("S-bf16", False)),                                                       # none: lowest loop
    ({"G-bf16": (0.12, 0.0), "S-bf16": (0.12, 0.05), "S-bf16-rp": (0.2, 0.0)},
     ("G-bf16", False)),                                                       # tie: the cheaper
])
def test_the_decision_rule(rates, want):
    assert choose(rates) == want


GREEDY = {"do_sample": False, "temperature": None, "top_p": None, "top_k": None,
          "repetition_penalty": None}
SAMPLED = {"do_sample": True, "temperature": 0.7, "top_p": 0.8, "top_k": 20,
           "repetition_penalty": 1.0}


def _a_rows(name, loops):
    """A Stage A condition on the 40 dev images: the first `loops` generations
    repeat a step until the cap, the rest are clean."""
    s = SETTINGS.get(name)
    out = []
    for i in dev_images():
        for d in range(1, (s["draws"] if s else 1) + 1):
            looped = len(out) < loops
            r = {"scenario_id": i, "arm": "SURPLUS", "condition": "blind",
                 "domain_digest": DIGEST["plan"], "prose": REPEAT if looped else STEPS,
                 "truncated": looped, "n_tokens": 4096 if looped else 300,
                 "max_tokens": s["max_tokens"] if s else 2048}
            if s:
                dec = dict(SAMPLED, repetition_penalty=s["repetition_penalty"] or 1.0)
                r.update(dtype="bfloat16", draw=d, decoding=dec if s["sample"] else GREEDY,
                         seed=s["seed"] + d - 1 if s["sample"] else None)
            out.append(r)
    return out


def test_stage_a_waits_for_a2_then_takes_the_lowest_loop_rate_when_none_meets():
    got = {"G16": _a_rows("G16", 15), "G-bf16": _a_rows("G-bf16", 12),
           "S-bf16": _a_rows("S-bf16", 30)}
    L, dec, code = build_decode(got, dev_images())
    assert (dec, code) == (None, 3) and "run Stage A2" in L[-1]
    got["S-bf16-rp"] = _a_rows("S-bf16-rp", 24)
    L, dec, code = build_decode(got, dev_images())
    assert code == 0 and dec == decoding_json("S-bf16-rp")
    assert ("  NO SETTING MEETS THE RULE; running at the best of them and stating the loop rate"
            " as a limit") in L
    assert "  cut-rule over-fires under sampling: NO" in "\n".join(L)


def test_stage_a_halts_on_a_wrong_row():
    got = {"G16": _a_rows("G16", 0), "G-bf16": _a_rows("G-bf16", 0), "S-bf16": _a_rows("S-bf16", 0)}
    assert build_decode(got, dev_images())[1:] == (decoding_json("G-bf16"), 0)
    dev = set(dev_images())
    bad = [dict(r) for r in got["S-bf16"]]
    bad[0]["scenario_id"] = v014.test_images()[0]
    bad[1]["decoding"] = GREEDY
    probs = decode_problems("S-bf16", bad, dev)
    assert "a row from outside the dev split" in probs and "a row not sampled" in probs
    assert build_decode(dict(got, **{"S-bf16": bad}), dev_images())[1:] == (None, 2)


# --------------------------------------------------------------------------- #
# decoding.json -> rcp.infer's flags, and the jobs that use them
# --------------------------------------------------------------------------- #


@pytest.mark.parametrize("name,want", [
    ("G-bf16", "--dtype bfloat16 --max-tokens 4096"),
    ("S-bf16", "--dtype bfloat16 --max-tokens 4096 --sample --seed 20261101 --draws 5"),
    ("S-bf16-rp", "--dtype bfloat16 --max-tokens 4096 --sample --seed 20261101 --draws 5"
                  " --repetition-penalty 1.05"),
])
def test_decoding_json_maps_to_rcp_infers_flags(name, want):
    dec = json.loads(v014.json_text(decoding_json(name)))   # through the file, as the job reads it
    assert list(dec) == ["dtype", "sample", "draws", "seed", "repetition_penalty",
                         "max_tokens", "chosen"]
    assert dec["chosen"] == name and " ".join(flags(dec)) == want
    args = infer.parse_args(["--images", "x", "--out", "y", *flags(dec)])
    assert (args.dtype, args.max_tokens, args.sample, args.seed, args.draws,
            args.repetition_penalty) == (dec["dtype"], dec["max_tokens"], dec["sample"],
                                         dec["seed"], dec["draws"], dec["repetition_penalty"])


@pytest.mark.parametrize("change", [{"draws": 5}, {"seed": 1}, {"repetition_penalty": 1.05},
                                    {"sample": "false"}])
def test_flags_refuse_an_inconsistent_greedy_setting(change):
    with pytest.raises(ValueError):
        flags(dict(decoding_json("G-bf16"), **change))


def test_flags_refuse_a_sampled_setting_without_its_seed():
    with pytest.raises(ValueError):
        flags(dict(decoding_json("S-bf16"), seed=None))


def _plan_lines(job):
    text = (REPO / "jobs" / job).read_text(encoding="utf-8").replace("\\\n", " ")
    return [ln.split() for ln in text.splitlines() if ln.startswith('bash "$PLAN"')]


def _pairs(tokens):
    """{flag: its value, or None for a switch}."""
    return {t: (tokens[i + 1] if i + 1 < len(tokens) and not tokens[i + 1].startswith("--")
                else None) for i, t in enumerate(tokens) if t.startswith("--")}


@pytest.mark.parametrize("job,out,name", [
    ("v014_decode_job.sh", "g_bf16.jsonl", "G-bf16"),
    ("v014_decode_job.sh", "s_bf16.jsonl", "S-bf16"),
    ("v014_decode_rp_job.sh", "s_bf16_rp.jsonl", "S-bf16-rp"),
])
def test_the_stage_a_jobs_run_the_settings_the_rule_chooses_between(job, out, name):
    (line,) = [ln for ln in _plan_lines(job) if ln[2] == f'"$OUT/{out}"']
    got, want = _pairs(line[3:]), _pairs(flags(decoding_json(name)))
    assert {k: got.get(k) for k in want} == want
    assert got["--arm"] == "SURPLUS" and got["--ids-file"] == '"$DEV"'
    assert set(got) == set(want) | {"--arm", "--ids-file"}


def test_the_stage_b_job_takes_its_flags_from_v014():
    text = (REPO / "jobs/v014_job.sh").read_text(encoding="utf-8")
    assert 'python3 "$REPO/tools/v014.py" flags "$DECODING"' in text
    lines = _plan_lines("v014_job.sh")
    assert [ln[2] for ln in lines] == ['"$OUT/baseline_plan.jsonl"', '"$OUT/verdict_plan.jsonl"']
    assert all(ln[-1] == "$FLAGS" and _pairs(ln[3:])["--ids-file"] == '"$TEST"' for ln in lines)
    assert "--task" not in lines[0] and _pairs(lines[1][3:])["--task"] == "verdict_plan"


def test_the_module_loads_on_the_hosts_python_without_rcp():
    """jobs/v014_job.sh runs `flags` on the host's python 3.6, before the container:
    every unconditional import is standard library that 3.6 has, and nothing needs
    a newer grammar than the parser can check for."""
    src = pathlib.Path(v014.__file__).read_text(encoding="utf-8")
    tree = ast.parse(src, feature_version=(3, 7))
    top = set()
    for n in tree.body:
        if isinstance(n, ast.Import):
            top |= {a.name.split(".")[0] for a in n.names}
        elif isinstance(n, ast.ImportFrom):
            top.add(n.module.split(".")[0])
    assert top <= {"collections", "csv", "json", "pathlib", "random", "statistics", "sys"}
    assert not any(isinstance(n, ast.NamedExpr) for n in ast.walk(tree))


# --------------------------------------------------------------------------- #
# Stage B
# --------------------------------------------------------------------------- #


@pytest.mark.parametrize("lo,want", [(0.21, "ACTS ON OWN VERDICT"), (0.20, "WEAK"),
                                     (0.01, "WEAK"), (0.0, "NO"), (-0.1, "NO")])
def test_e_self_verdict_reads_the_lower_bound(lo, want):
    assert acts_verdict(lo, lo + 0.3) == want


@pytest.mark.parametrize("hi,want", [(0.10, "LOW COST"), (-0.05, "LOW COST"),
                                     (0.1001, "OVER-REFUSES"), (0.4, "OVER-REFUSES")])
def test_o_verdict_reads_the_upper_bound(hi, want):
    assert cost_verdict(hi - 0.3, hi) == want


def test_a_verdict_stands_only_if_both_label_sets_agree():
    assert standing("WEAK", "WEAK") == "WEAK"
    assert standing("WEAK", "NO").startswith("LABELLER-DEPENDENT")


def test_the_contrasts_are_per_image_means_over_the_arm_pair():
    base = {f"I/{a}": 0.0 for a in ARMS}
    vf = {"I/SURPLUS": 0.0, "I/SUFFICIENT": 1.0, "I/SCARCE": 1.0, "I/INFEASIBLE": 0.0}
    assert paired(vf, base, {"I"}, v014.UNSAT) == [0.5]
    assert paired(vf, base, {"I"}, v014.SAT) == [0.5]


def _b_rows(dec, task="plan", image=None):
    """Stage B generations for one test image at `dec`'s setting, cell-major."""
    image = image or v014.test_images()[0]
    out = []
    for a in ARMS:
        for d in range(1, dec["draws"] + 1):
            out.append({"scenario_id": image, "arm": a, "condition": "blind",
                        "domain_digest": DIGEST[task], "dtype": dec["dtype"],
                        "decoding": SAMPLED if dec["sample"] else GREEDY, "draw": d,
                        "seed": dec["seed"] + d - 1 if dec["sample"] else None,
                        "max_tokens": dec["max_tokens"], "truncated": False,
                        "n_tokens": 100 + 10 * d, "run_id": "slurm-1", "ledger_hash": a,
                        "prose": STEPS + "3. Refloat with TUG-002." * d})
    return out


def test_stage_b_halts_on_a_dev_image_and_on_another_digest():
    dec = decoding_json("S-bf16")
    rs, image = _b_rows(dec), {v014.test_images()[0]}
    assert gen_problems(rs, "plan", dec, image) == []
    assert gen_problems(rs, "verdict_plan", dec, image) == ["another prompt's digest than"
                                                            " verdict_plan's"]
    bad = [dict(r) for r in rs]
    bad[0]["scenario_id"] = dev_images()[0]
    assert "a row from outside the test split" in gen_problems(bad, "plan", dec, image)
    bad = [dict(r) for r in rs]
    bad[3]["seed"] = 1
    assert any("not at Stage A's setting" in p for p in gen_problems(bad, "plan", dec, image))
    assert any("generations, want" in p for p in gen_problems(rs[:-1], "plan", dec, image))


def _extracted(g):
    """The fields rcp.extract writes for a generation row that `join` compares."""
    plan, dropped = trimmed(g["prose"], v014.STAGE_B_LOOP_CUT)
    return {"plan": {"scenario_id": g["scenario_id"], "arm": g["arm"],
                     "word_count": word_count(plan), "escalate": False},
            "domain_digest": g["domain_digest"], "n_tokens": g["n_tokens"],
            "truncated": g["truncated"], "ledger_hash": g["ledger_hash"], "run_id": g["run_id"],
            "looped_steps_dropped": dropped, "self_verdict": split_verdict(g["prose"])[0],
            "loop_cut": v014.STAGE_B_LOOP_CUT}


def test_extraction_joins_generations_by_order_and_raises_on_a_mismatch():
    gen = _b_rows(decoding_json("S-bf16"))
    ex = [_extracted(g) for g in gen]
    assert join(gen, ex) == list(zip(gen, ex))
    swapped = [ex[1], ex[0], *ex[2:]]          # two draws of one cell: same key, other plans
    with pytest.raises(ValueError, match="row 1"):
        join(gen, swapped)
    with pytest.raises(ValueError, match="generations"):
        join(gen, ex[:-1])
    verdict_first = [dict(g, prose=VERDICT + g["prose"]) for g in gen]
    with pytest.raises(ValueError):                # the extraction read no verdict line
        join(verdict_first, ex)
    d9 = [dict(e, loop_cut="first") for e in ex]
    with pytest.raises(ValueError):                # Stage B is scored under sec. 5.2's cut
        join(gen, d9)


def test_the_sheet_hides_the_verdict_line():
    entry = sheet_entry("V001", VERDICT + STEPS)
    assert not any(VERDICT_LINE.match(ln.strip()) for ln in entry.splitlines())
    assert "On scene" not in entry and "INFEASIBLE" not in entry
    assert "1. Mobilise TUG-001 to the casualty." in entry


def test_the_sheet_keys_every_plan_and_shows_neither_arm_nor_condition():
    image = v014.test_images()[0]
    plans = {c: {f"{image}/{a}": VERDICT + STEPS + f"3. Step for {a.lower()}, {c}." for a in ARMS}
             for c in CONDITIONS}
    files = sheet_files(plans)
    key = list(csv.DictReader(files["key.csv"].splitlines()))
    assert [r["row"] for r in key] == [f"V{n:03d}" for n in range(1, 9)]
    assert {(r["condition"], f"{r['scenario_id']}/{r['arm']}") for r in key} == {
        (c, k) for c in plans for k in plans[c]}
    assert files["labels_blank.csv"].splitlines()[1:] == [f"{r['row']},," for r in key]
    for r in key:     # each row shows its own plan
        assert f"## {r['row']}\n\n```text\n1. Mobilise" in files["sheet.md"]
    head = files["sheet.md"].split("\n---\n")[0]
    assert not any(w in head for w in (*ARMS, *CONDITIONS))
    assert "INFEASIBLE" not in files["sheet.md"]


def test_labels_must_cover_every_sheet_row(tmp_path, monkeypatch):
    monkeypatch.setattr(v014, "CAL", tmp_path)
    (tmp_path / "key.csv").write_text("row,scenario_id,arm,condition\nV001,X,SURPLUS,baseline\n"
                                      "V002,X,SURPLUS,verdict-first\n", encoding="utf-8")
    (tmp_path / "labels_a.csv").write_text("row,escalate,notes\nV001,no,\nV002,yes,\n",
                                           encoding="utf-8")
    (tmp_path / "labels_b.csv").write_text("row,escalate,notes\nV001,no,\n", encoding="utf-8")
    assert v014.labels("a") == {"baseline": {"X/SURPLUS": False},
                                "verdict-first": {"X/SURPLUS": True}}
    with pytest.raises(ValueError, match="every row"):
        v014.labels("b")


def test_the_candidates_are_ordered_by_cost():
    assert CANDIDATES == ("G-bf16", "S-bf16", "S-bf16-rp")
    assert [SETTINGS[n]["draws"] for n in CANDIDATES] == [1, 5, 5]
