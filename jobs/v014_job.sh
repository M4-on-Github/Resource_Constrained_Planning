#!/bin/bash
# -----------------------------------------------------------------------------
# RCP v0.14 Stage B: verdict first (plan_v014.md). Track E test images, all four
# arms, blind. First the baseline, v0.10's plan task; then the verdict-first
# task (`verdict_plan`): the probe_feasible verdict line, then the same plan
# request. Both at the decoding Stage A chose, read from cal/v014/decoding.json;
# the job refuses to run without it.
#
# Each stage is jobs/plan_job.sh, with --resume on. At 5 draws per cell this is
# 2 x 280 x 5 = 2800 generations, more than one 8-hour job writes: resubmit the
# same line until both files are complete. A finished stage is skipped without
# loading the model. Extraction is a separate job per file afterwards:
#
#   sbatch --exclude=pleiades-1-3 jobs/v014_job.sh
#   sbatch jobs/extract_job.sh results/v014/baseline_plan.jsonl
#   sbatch jobs/extract_job.sh results/v014/verdict_plan.jsonl
#
#SBATCH -p pleiades
#SBATCH --constraint=RTX6000ADA
#SBATCH --gpus=1
#SBATCH --cpus-per-task=8
#SBATCH --mem=64G
#SBATCH --time=8:00:00
#SBATCH -J rcp_v014
#SBATCH --output=logs/rcp_v014_%j.out
#SBATCH --error=logs/rcp_v014_%j.err
# -----------------------------------------------------------------------------

set -euo pipefail
REPO="${SLURM_SUBMIT_DIR:-$(cd "$(dirname "$0")/.." && pwd)}"
PLAN="$REPO/jobs/plan_job.sh"
OUT=results/v014
TEST=cal/v014/test_ids.txt
DECODING="$REPO/cal/v014/decoding.json"

[ -f "$DECODING" ] || { echo "ERROR: $DECODING not found. Stage B runs at the setting" \
    "Stage A chose: run 'python3 tools/v014.py decode-report' first." >&2; exit 1; }
# The flags come from tools/v014.py, a pure function of decoding.json, run by the
# host's python3 (3.6 here) before the container: the shell never parses JSON.
FLAGS="$(python3 "$REPO/tools/v014.py" flags "$DECODING")" || {
    echo "ERROR: tools/v014.py could not read $DECODING" >&2; exit 1; }
echo " Stage A setting: $FLAGS"

# $FLAGS unquoted on purpose: one word per flag
# 1. Baseline: v0.10's plan task
bash "$PLAN" "$OUT/baseline_plan.jsonl" --ids-file "$TEST" $FLAGS

# 2. Verdict first
bash "$PLAN" "$OUT/verdict_plan.jsonl" --ids-file "$TEST" --task verdict_plan $FLAGS
