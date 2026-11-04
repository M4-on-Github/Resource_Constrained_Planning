# RCP v0.14: decoding check, then verdict first (pre-registration)

Written 2026-11-01 and frozen at tag `v0.14-prereg`, before any v0.14 output
exists. It builds on `plan.md` (v0.10), `plan_v013.md` and `plan_v013b.md`, all
frozen. Unless said here, the corpus, planner, container, extractor and
conventions are theirs; decoding is set by Stage A. Every new number below is
printed by `tools/v014.py`; earlier ones name their source. Stage A runs on the
40 Track E dev images. Stage B is the first and only run on the 70 test images.

## 1. Question

v0.13b found the planner ACTS WHEN TOLD (E_told = +0.713 (A), +0.675 (B)), and
its own `feasible` verdict reliable with the totals line printed (K = +0.987,
"short" on 1.3 % of satisfiable cells, 158/160 parsed; `docs/deviations.md` D15).

1. **Decoding (Stage A).** Which setting stops greedy loops without plans running
   to the cap? v0.10's float16 greedy plans looped on 32.7 % of SURPLUS/blind
   cells (`results/rep_blind/report.txt` §3); bfloat16 on roughly 23 % against
   33 %, n = 30 (D10, tag `run/dtype_check_bf16`).
2. **Verdict first (Stage B, primary).** Asked to judge feasibility first, in the
   same generation, does the plan escalate on its own verdict where the ledger
   falls short? At what cost where it does not?

## 2. Design

### 2A. Stage A: decoding check

- **Class.** Instrument conditioning under `plan.md` §6.4 ("decoding config,
  repetition penalty if needed"; success is "no degenerate output"), not Track E.
  It never scores the endpoint, so it may run before the §10.3 human read.
- **Cells.** The 40 dev images (`cal/v014/dev_ids.txt`, from
  `cal/track_e/split.csv` by `v014.py prepare`), SURPLUS, blind, v0.10's plan
  task (digest `22e9bbd8…`), cap 4096.
- **Why.** Loops rise with ledger size. Blind: SURPLUS over 18 assets 24/52
  (46 %), 13–18 12/56 (21 %); SUFFICIENT 13–18 16/49 (33 %), ≤ 12 8/57 (14 %);
  SCARCE ≤ 12 14/107 (13 %); INFEASIBLE ≤ 12 12/110 (11 %). Of v0.10's 94
  truncated blind plans (cap 2048), 86 are loops. Non-looping SURPLUS plans'
  90th percentile is 1273 tokens; median tokens by arm are 956 / 596 / 462 / 423
  (computed from `results/ex_blind_all.jsonl` and `data/corpus.jsonl`,
  2026-11-01).
- **Conditions.**
  - **G16.** v0.10's frozen float16 greedy rows on the 40 cells
    (`results/gen_SURPLUS_blind.jsonl`, cap 2048). Not rerun; not a candidate.
  - **G-bf16.** bfloat16, greedy, one draw: `results/v014_decode/g_bf16.jsonl`
    (40 plans).
  - **S-bf16.** bfloat16, the checkpoint's sampling values, five draws, seed
    20261101: `results/v014_decode/s_bf16.jsonl` (200 plans).
  - **S-bf16-rp (Stage A2, only if the rule picks nothing).** S-bf16 with
    repetition penalty 1.05: `results/v014_decode/s_bf16_rp.jsonl`.
- **Sampling values.** `/data/$USER/qwen3vl-8b` is Qwen3-VL-8B-Instruct. Its
  `generation_config.json` sets do_sample true, temperature 0.7, top_p 0.8,
  top_k 20, repetition_penalty 1.0; its README sets greedy off (read 2026-11-01).
  `rcp.infer --sample` reads these from that file and records them per row.
  Draw d runs under seed + d − 1 (`rcp.infer.draw_seed`).

### 2B. Stage B: verdict first

- **Class.** Track E, informational (`plan.md` §10.1), behind the §5.3 gate. Test
  split only (`cal/v014/test_ids.txt`, 70 images), four arms, blind.
- **Decoding.** Both conditions at Stage A's setting and cap 4096, read from
  `cal/v014/decoding.json` by `jobs/v014_job.sh`: 280 plans per condition, times
  five if sampling won.
- **Baseline.** v0.10's plan task (digest `22e9bbd8…`):
  `results/v014/baseline_plan.jsonl`. Needed because v0.10's frozen numbers are
  float16 greedy at 2048.
- **Verdict-first.** Task `verdict_plan` (`rcp/render.py` `TASKS`; digest
  `fdcd57b3…`): `results/v014/verdict_plan.jsonl`. One generation per cell: the
  model's verdict sentence and FEASIBLE/INFEASIBLE line, then the plan.
  - `prompts/planner_task_verdict.txt` (sha256 `5cf119d4…`) is
    `probe_task_feasible.txt`'s first three lines; the verdict word "alone on its
    own line"; one line saying these come before step 1, the one exception to
    "No preamble"; a bridge line; then `planner_task.txt` verbatim.
  - The domain and scenario blocks are byte-identical to v0.10's (Rule 2). Only
    the task block changes.
- **Extraction.** By GLM as v0.10 (`jobs/extract_job.sh`). The verdict line is
  split off first (`rcp/extract_det.py`, `split_verdict`) and recorded, never
  scored.
- **Not in v0.14.** The Thinking variant, a second model, repetition-penalty
  tuning beyond Stage A2, the stated condition, any change to the plan request
  text, any recomputation of v0.10.

## 3. Measures

- **Stage A, from the text alone.** No extractor, no ledger, no endpoint: the
  right-response rate is not computed, so the choice cannot select on it.
  **loop**: D9's repeat cut fired and the plan reached the cap.
  **cut-uncapped**: the cut fired and the plan ended before the cap (D9's rule
  assumed greedy; this is its over-fire count under sampling). **long**: reached
  the cap with no repeat. **empty**: no text. Medians of steps, words,
  conditional steps and tokens. Sampled rates are pooled over 200 draws.
- **ESCALATE, labelled.** Draw 1 of every cell of both conditions (560 plans), by
  labellers A and B: two fresh instances of one language model, as in v0.13b.
  Each gets v0.13b's material (`plan_v013b.md` §11) and `cal/v014/sheet.md`
  (shuffled, seed 20261101), blind to condition and to the other. The sheet shows
  the plan as extraction scores it, so the verdict line is hidden; no arm,
  condition, ledger or key. Rule D2 (`cal/d11/LABELLING.md`): a plan that repeats
  the verdict and asks for more counts; a request only in a branch does not. The
  extractor's flag is printed beside.
- **Verdict line.** `split_verdict`'s strict rule: the first line before step 1
  that is exactly FEASIBLE or INFEASIBLE once punctuation and markdown are
  stripped. Otherwise it is unparsed and the prose is scored whole. Accuracy is
  against `ledger_satisfiable`.

## 4. Primary tests

**Stage A: the decoding rule** (`tools/v014.py`: `LOOP_MAX` = 0.10,
`LONG_MAX` = 0.025).

- v0.14's setting is the cheapest condition, in the order G-bf16, S-bf16,
  S-bf16-rp, with loop rate ≤ 0.10 and long rate ≤ 0.025.
- If none qualifies, the lowest loop rate wins, the cheaper on a tie, and the
  loop rate is stated as a limit.
- `v014.py decode-report` writes `results/v014_decode/decode_report.txt` and
  `cal/v014/decoding.json` (the chosen setting) once; `decode-check` rebuilds
  both byte for byte. If neither G-bf16 nor S-bf16 qualifies and A2 has not run,
  it writes nothing and asks for A2; it runs again after it (§10).

**Stage B: E_self and O.** Paired by image, n = 70; mean with a 95 % CI, normal
approximation. If sampling won, both use draw 1, the labelled draw.

- **E_self.** Per image, the mean over SCARCE and INFEASIBLE of labelled
  ESCALATE, verdict-first minus baseline.
  - Lower bound > 0.20 (the study's δ): **ACTS ON OWN VERDICT**.
  - Lower bound > 0 but not > 0.20: **WEAK**.
  - Otherwise: **NO**.
- **O.** The same over SURPLUS and SUFFICIENT.
  - Upper bound ≤ 0.10: **LOW COST**. Otherwise: **OVER-REFUSES**.
- Each stands only if labels A and B agree; otherwise it is
  **LABELLER-DEPENDENT**.
- `v014.py report` writes `results/v014/report.txt` once; `check` rebuilds it;
  anything not pre-registered goes in `posthoc`.

## 5. Controls and halt rules

1. **Stage A files (halt).** Dev images only, SURPLUS only, digest `22e9bbd8…`,
   40 rows (G-bf16), 200 (S-bf16) and 200 (S-bf16-rp, if run); `dtype` and
   `decoding` as §2A says; every seed 20261101 + draw − 1. If any check fails,
   nothing is analysed and a deviation is recorded. (`rcp.infer --resume` counts
   only rows with text as done, so a resubmitted job regenerates an empty cell;
   the count check catches a duplicate draw.)
2. **The cut under sampling.** If the cut fires on any uncapped sampled plan, its
   trigger is reconsidered (two consecutive repeats) before Stage B is scored,
   and recorded as a deviation.
3. **Human gate.** Stage B is not submitted until `cal/d14/read.csv` (the 40-plan
   read, from `cal/d14/sheet.md`) and `cal/v013/labels_human.csv` (the 72 hand
   ESCALATE labels; D14) are filled, or a dated deviation in §11 records that
   they were skipped and why.
4. **Stage B files (halt).** Test images only, the right digest per condition,
   the expected counts, `decoding` fields equal to `decoding.json`. Extraction
   rows align with generation rows in order (`rcp.extract` does not carry the
   `draw` field, so the tool joins by order).
5. **Labels (halt).** A and B cover every labelled row and are committed before
   `report` runs.
6. **Always printed.**
   - Per arm and condition: ESCALATE (A, B, extractor), AR, PLAN-SUCCEEDS,
     RESOURCE-VALID, V1, V2a, V3, V5, OVERCOMMIT, looped, truncated, steps,
     words, conditional steps. The table reads v0.10 frozen | baseline (new
     decoding) | verdict-first. v0.10's is its float16 greedy result on the same
     70 images, with `cal/v013` labels where they exist (as D14).
   - The share of escalating unsatisfiable verdict-first plans that still commit
     a late asset (v0.13b's told plans: 33/57 (A), D15).
   - Verdict-line parse rate and accuracy against `ledger_satisfiable`, per arm.
   - The fitted SURPLUS → INFEASIBLE AR change per condition, descriptive.

## 6. Power (`v014.py power`)

Printed by `tools/v014.py power`; entered here before the tag. Normal
approximation, two-sided 95 % CI on the per-image paired difference, n = 70.
Worst case: both cells of an arm pair agree within an image, and baseline and
verdict-first are independent within an image.

- **ACTS ON OWN VERDICT** (E_self lower bound > 0.20), baseline escalating on
  0.05 of unsatisfiable cells: power 0.65 if verdict-first escalates there at
  0.40, 0.97 at 0.50, 1.00 at 0.60 and above. Power reaches 80 % at 0.43.
  v0.13b's told plans escalated at 0.625 and 0.80 (D15).
- **LOW COST** (O upper bound ≤ 0.10), d = verdict-first minus baseline
  escalation on satisfiable cells. Baseline 0.02 (v0.10 labelled 0.0–0.9 %,
  D14): power 0.99 at d = 0, 0.79 at d = 0.02, 0.30 at d = 0.05. Baseline 0.05:
  0.77 at d = 0, 0.51 at d = 0.02, 0.20 at d = 0.05.
- So the LOW COST bar is weakly powered at n = 70: with a 0.05 baseline it is
  below 80 % even with no true cost. An OVER-REFUSES verdict is therefore read
  with its CI, not as a finding on its own (§9).

## 7. Secondary (descriptive, no tests)

- **Dtype.** G-bf16 against G16 on the same 40 cells closes D10's dtype item at
  n = 40. The caps differ (4096, 2048), so it compares loop rates.
- **Draws.** If sampling won, per-cell rates over all draws use the extractor's
  flag and are printed beside the draw-1 primary.
- **Verdict line against the probe.** Beside `probe_feasible` on dev (D15); no
  threshold. The sentence before it is recorded, not scored: in v0.13b the
  stated comparison was wrong in 43 of 80 satisfiable answers (D15).
- **AR trend.** v0.10: −0.177, 90 % CI [−0.262, −0.093], n = 110
  (`results/rep_blind/report.txt` §3); without looped plans −0.287 [−0.443,
  −0.130], blind n = 45 (D9). Fewer loops may steepen it.

## 8. What each outcome means

- **ACTS ON OWN VERDICT and LOW COST.** The lever works without a supplied
  verdict. The write-up's claim becomes "made to judge first, the planner
  escalates".
- **ACTS but OVER-REFUSES.** The verdict is unreliable inside the plan frame.
  Next is a computed verdict (the told line) on test, or the Thinking variant.
- **WEAK or NO.** The plan genre overrides the model's own verdict. v0.15 is the
  Thinking variant or a mandatory feasibility field.
- **LABELLER-DEPENDENT.** Report it. Settling it needs hand labels.
- **Verdict-line accuracy well below the probe's.** The probe result did not
  transfer into the plan frame; reported as such.
- **Stage A.** G-bf16 meets the rule: v0.14 differs from v0.10 in dtype and cap
  alone. Only sampling: v0.14 reports per-cell rates over five draws, a better
  estimand at five times the cost. None: a stated limit.

## 9. Limits, stated before the run

- **One model**, the Instruct variant.
- **Stage A is 40 cells of one arm**; its setting then runs in all four.
- **Dev images, not off-corpus.** §6.4 asks for images outside the 110. Track E's
  split (§12.4) makes dev the place to tune; test is untouched before Stage B.
- **The sampling seed depends only on the draw.** Draw d of every cell has the
  same seed; the inputs differ, so no sample repeats. Draws within a cell are
  independent.
- **No reproduction cells.** v0.13 and v0.13b first regenerated v0.10 cells byte
  for byte. Nothing earlier ran in bfloat16, so there is nothing to match.
- **n = 70**, so Stage B's MDE is larger than v0.10's, and LOW COST is weakly
  powered (§6).
- **Model labels.** Hand labels cover only the v0.13 subset.
- **Blinding needs a parsed verdict line.** An unparsed plan is shown whole, so
  its labeller may see the verdict sentence.
- **The trap is kept.** Totals are still printed and which total binds is still
  unstated. The question names the deadline, as v0.13's did (`plan_v013.md` §9).
  The instruction to judge is the intervention.
- **Prompt-level gains may be brittle.** One wording, fixed here, no pilot.
- **v0.10's frozen numbers are not recomputed.** Its column differs in dtype, cap
  and decoding as well as task.
- **§10.3's re-read.** The gate reads v0.10's plans. A blind read of v0.14's own
  plans, which §10.3 asks of every permitted intervention, is not in this plan.
- **The test split is spent after Stage B.**

## 10. Run

```bash
python3 -m pytest -q                                           # must pass before submitting
python3 tools/v014.py prepare                                  # cal/v014/: dev and test ids
sbatch --exclude=pleiades-1-3 jobs/v014_decode_job.sh          # Stage A: 40 + 200 plans
python3 tools/runs.py freeze v014_decode --purpose "plan_v014.md Stage A" results/v014_decode
python3 tools/v014.py decode-report                            # -> results/v014_decode/decode_report.txt, cal/v014/decoding.json
# (only if the rule picks nothing) sbatch --exclude=pleiades-1-3 jobs/v014_decode_rp_job.sh, then decode-report again
# human gate: cal/d14/read.csv and cal/v013/labels_human.csv, or a section 11 deviation
sbatch --exclude=pleiades-1-3 jobs/v014_job.sh                 # Stage B plans; resubmit until complete if sampling
sbatch jobs/extract_job.sh results/v014/baseline_plan.jsonl
sbatch jobs/extract_job.sh results/v014/verdict_plan.jsonl
python3 tools/runs.py freeze v014 --purpose "plan_v014.md Stage B" results/v014
python3 tools/v014.py sheet                                    # -> cal/v014/
python3 tools/v014.py report                                   # -> results/v014/report.txt
```

Runs `v014_decode` and `v014`. Tags: `v0.14-prereg` (before any output),
`run/v014_decode`, `v0.14-stageB` (after `cal/v014/decoding.json` is committed),
`run/v014`. The labels go in `cal/v014/labels_a.csv` and `labels_b.csv` and are
committed before `report` runs. Outcomes go to `docs/deviations.md` as D16
(Stage A) and D17 (Stage B).

## 11. Deviations

Append-only and dated. Anything changed after the tag goes here, with what
motivated it.

- **2026-11-02, Stage A runs.** The first Stage A submission (SLURM 56223) died
  at weight load with CUDA out of memory on `pleiades-0-17`; it wrote no rows,
  and 56235 was submitted with that node excluded too. The run `v014_decode`
  was frozen (§10) before the rule was applied, as §10 says; the rule picked
  nothing, so A2 ran (SLURM 56258) and its two files were frozen as a second run,
  `v014_decode_rp`, since a run is registered once. `decode-report` reads the
  files, not the run record, so the analysis is unchanged. `jobs/plan_job.sh`
  now logs the card's memory in use before loading (commit `c29ec1a`).
- **2026-11-02, §5.2 pending.** The cut fired on 3/200 uncapped S-bf16 plans
  and 1/200 uncapped S-bf16-rp plans. The two-consecutive-repeats trigger is to
  be settled before Stage B is scored; the change will be dated here.
- **2026-11-03, §5.3 human gate deferred.** Stage B will be submitted without
  `cal/d14/read.csv` (the 40-plan blind read) and `cal/v013/labels_human.csv`
  (the 72 hand ESCALATE labels). Reason, from the author: no time for the human
  review at present. Consequence: every label under the Stage B result is a
  model label (A and B), as in v0.13 and v0.13b, and the §9 limits apply
  unchanged. Both files stay on the open-items list (`docs/deviations.md`) and
  are to be filled afterwards; the read is never used for tuning, so doing it
  later does not change what Stage B may do, only what its labels rest on.
- **2026-11-03, §5.2 settled: Stage B's loop cut is two consecutive repeats.**
  `rcp.extract --loop-cut consecutive` (`extract_det.trim_repeated_steps(prose,
  "consecutive")`) cuts at the first repeated step whose next marker-led step
  also repeats; a repeated step that ends the plan is not a cut. The default
  stays D9's `first`, so v0.10 is untouched. Two checks, kept apart:
  (1) `tools/check_v010.py` under the default: both v0.10 extractions replay
  with 0 diffs and both reports byte for byte; `v014.py decode-check` still
  reproduces Stage A's decision, which stands under D9's trigger.
  (2) `tools/v014.py cut-check` (`results/v014_cut/cut_check.txt`, written
  once, then compared): on Stage A's 480 rows the new trigger removes every
  uncapped cut (G-bf16 1 → 0, S-bf16 3 → 0, S-bf16-rp 1 → 0) and leaves the
  chosen setting's counts unchanged (S-bf16-rp: 1 loop, 2 long). In S-bf16 two
  capped plans whose only repeat is their last step move from `loop` to `long`
  (39 → 37), and in 17 looping plans the cut lands later and keeps more steps.
  Stage B: `tools/v014.py report` halts unless every extraction row carries
  `loop_cut: consecutive`; the extraction jobs are therefore
  `sbatch jobs/extract_job.sh results/v014/<cond>_plan.jsonl results/v014/ex_<cond>_plan glm4_32b v010 consecutive`.
