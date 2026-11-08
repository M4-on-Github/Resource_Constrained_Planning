#!/bin/bash
# -----------------------------------------------------------------------------
# RCP v0.14, all 110 images: both prompts on all four arms at Stage A's setting,
# generated fresh into one folder. Descriptive run, not in plan_v014.md; the
# pre-registered result stays Stage B's on the 70 test images (results/v014,
# frozen, never touched by this job). The 40 dev images chose the decoding and
# the verdict wording, so any all-110 figure is reported beside that result,
# never pooled into it as the primary.
#
# Same two stages as jobs/v014_job.sh, same flags from cal/v014/decoding.json,
# no --ids-file: rcp.infer takes every image in data/manifest.csv. Per prompt
# 110 x 4 arms x 5 draws = 2200 generations, 4400 in all, about 24 to 30 hours
# at Stage B's pace. The argument picks the prompt, so the two run side by side
# on two GPUs, each about 12 to 15 hours, into different files of the same
# folder. --resume is on, so if a job times out or a node fails, resubmit the
# same line and it continues from the cells already written. Then one
# extraction job per file:
#
#   sbatch --exclude=pleiades-1-3 jobs/v014_all_job.sh baseline
#   sbatch --exclude=pleiades-1-3 jobs/v014_all_job.sh verdict
#   sbatch --exclude=pleiades-1-3 jobs/extract_job.sh results/v014_all/baseline_plan.jsonl results/v014_all/ex_baseline_plan glm4_32b v010 consecutive
#   sbatch --exclude=pleiades-1-3 jobs/extract_job.sh results/v014_all/verdict_plan.jsonl  results/v014_all/ex_verdict_plan  glm4_32b v010 consecutive
#
#SBATCH -p pleiades
#SBATCH --constraint=RTX6000ADA
#SBATCH --gpus=1
#SBATCH --cpus-per-task=8
#SBATCH --mem=64G
#SBATCH --time=20:00:00
#SBATCH -J rcp_v014_all
#SBATCH --output=logs/rcp_v014_all_%j.out
#SBATCH --error=logs/rcp_v014_all_%j.err
# -----------------------------------------------------------------------------
set -euo pipefail

STAGE="${1:?Usage: sbatch jobs/v014_all_job.sh baseline|verdict}"
case "$STAGE" in baseline|verdict) ;; *)
    echo "ERROR: stage must be 'baseline' or 'verdict', got '$STAGE'" >&2; exit 1 ;; esac

REPO="${SLURM_SUBMIT_DIR:-$(cd "$(dirname "$0")/.." && pwd)}"
cd "$REPO"
PLAN="$REPO/jobs/plan_job.sh"
OUT=results/v014_all
DECODING="$REPO/cal/v014/decoding.json"

[ -f "$DECODING" ] || { echo "ERROR: $DECODING not found." >&2; exit 1; }
# The flags come from tools/v014.py, a pure function of decoding.json, run by the
# host's python3 before the container: the shell never parses JSON.
FLAGS="$(python3 "$REPO/tools/v014.py" flags "$DECODING")" || {
    echo "ERROR: tools/v014.py could not read $DECODING" >&2; exit 1; }
echo " Stage A setting: $FLAGS"
mkdir -p "$OUT"

# $FLAGS unquoted on purpose: one word per flag
case "$STAGE" in
    # Baseline: v0.10's plan task, all 110 images
    baseline) bash "$PLAN" "$OUT/baseline_plan.jsonl" $FLAGS ;;
    # Verdict first, all 110 images
    verdict)  bash "$PLAN" "$OUT/verdict_plan.jsonl" --task verdict_plan $FLAGS ;;
esac
