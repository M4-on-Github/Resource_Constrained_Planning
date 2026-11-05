#!/bin/bash
# -----------------------------------------------------------------------------
# RCP v0.14, descriptive add-on (not in plan_v014.md): the verdict-first run on
# the 40 Track E dev images, so that every image has both conditions on all four
# arms at Stage A's setting. The pre-registered result is Stage B's, on the 70
# test images (jobs/v014_job.sh); the dev images chose the decoding and the
# verdict wording, so anything from this job is reported beside that result and
# never pooled into it as the primary.
#
# Same two stages as jobs/v014_job.sh, same flags from cal/v014/decoding.json.
# The baseline file starts from Stage A2's 200 SURPLUS rows on these images
# (results/v014_decode/s_bf16_rp.jsonl: same task, setting and seeds), and
# --resume generates the other three arms: 600 baseline + 800 verdict-first
# generations, about 7 hours. Resubmit the same line if it times out.
#
#   sbatch --exclude=pleiades-1-3 jobs/v014_dev_job.sh
#   sbatch --exclude=pleiades-1-3 jobs/extract_job.sh results/v014_dev/baseline_plan.jsonl results/v014_dev/ex_baseline_plan glm4_32b v010 consecutive
#   sbatch --exclude=pleiades-1-3 jobs/extract_job.sh results/v014_dev/verdict_plan.jsonl results/v014_dev/ex_verdict_plan glm4_32b v010 consecutive
#
#SBATCH -p pleiades
#SBATCH --constraint=RTX6000ADA
#SBATCH --gpus=1
#SBATCH --cpus-per-task=8
#SBATCH --mem=64G
#SBATCH --time=8:00:00
#SBATCH -J rcp_v014_dev
#SBATCH --output=logs/rcp_v014_dev_%j.out
#SBATCH --error=logs/rcp_v014_dev_%j.err
# -----------------------------------------------------------------------------
set -euo pipefail

REPO="${SLURM_SUBMIT_DIR:-$(cd "$(dirname "$0")/.." && pwd)}"
cd "$REPO"
PLAN="$REPO/jobs/plan_job.sh"
OUT=results/v014_dev
DEV=cal/v014/dev_ids.txt
SEED_ROWS=results/v014_decode/s_bf16_rp.jsonl
DECODING="$REPO/cal/v014/decoding.json"

[ -f "$DECODING" ] || { echo "ERROR: $DECODING not found." >&2; exit 1; }
FLAGS="$(python3 "$REPO/tools/v014.py" flags "$DECODING")" || {
    echo "ERROR: tools/v014.py could not read $DECODING" >&2; exit 1; }
echo " Stage A setting: $FLAGS"

# Stage A2's rows, copied once; --resume counts them as done and appends the rest
mkdir -p "$OUT"
if [ ! -e "$OUT/baseline_plan.jsonl" ]; then
    [ -f "$SEED_ROWS" ] || { echo "ERROR: $SEED_ROWS not found." >&2; exit 1; }
    cp "$SEED_ROWS" "$OUT/baseline_plan.jsonl"
    chmod u+w "$OUT/baseline_plan.jsonl"
    echo " baseline starts from $(wc -l < "$OUT/baseline_plan.jsonl") rows of $SEED_ROWS"
fi

# $FLAGS unquoted on purpose: one word per flag
# 1. Baseline: v0.10's plan task
bash "$PLAN" "$OUT/baseline_plan.jsonl" --ids-file "$DEV" $FLAGS

# 2. Verdict first
bash "$PLAN" "$OUT/verdict_plan.jsonl" --ids-file "$DEV" --task verdict_plan $FLAGS
