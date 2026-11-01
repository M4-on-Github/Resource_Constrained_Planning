#!/bin/bash
# -----------------------------------------------------------------------------
# RCP v0.14 Stage A: the decoding check (plan_v014.md). Dev images, SURPLUS
# only, blind, v0.10's plan task, cap 4096. SURPLUS is where greedy float16
# loops most (D9), so it is the arm that can tell decodings apart. Two
# conditions, in the checkpoint's own dtype: greedy, one generation per image;
# then sampled with the checkpoint's generation_config.json, 5 seeded draws per
# image (seeds 20261101..20261105). `python3 tools/v014.py decode-report` then
# applies the rule and writes cal/v014/decoding.json, the setting Stage B runs
# at (jobs/v014_job.sh).
#
# Each stage is jobs/plan_job.sh, so the container, image probe and environment
# records are the study's, and --resume is on: a job killed at walltime is
# resubmitted and writes only the draws it has not written yet.
#
#   sbatch --exclude=pleiades-1-3 jobs/v014_decode_job.sh
#
#SBATCH -p pleiades
#SBATCH --constraint=RTX6000ADA
#SBATCH --gpus=1
#SBATCH --cpus-per-task=8
#SBATCH --mem=64G
#SBATCH --time=8:00:00
#SBATCH -J rcp_v014_decode
#SBATCH --output=logs/rcp_v014_decode_%j.out
#SBATCH --error=logs/rcp_v014_decode_%j.err
# -----------------------------------------------------------------------------

set -euo pipefail
REPO="${SLURM_SUBMIT_DIR:-$(cd "$(dirname "$0")/.." && pwd)}"
PLAN="$REPO/jobs/plan_job.sh"
OUT=results/v014_decode
DEV=cal/v014/dev_ids.txt

# 1. G-bf16: bfloat16 greedy, 1 draw (40 generations)
bash "$PLAN" "$OUT/g_bf16.jsonl" --ids-file "$DEV" --arm SURPLUS --dtype bfloat16 --max-tokens 4096

# 2. S-bf16: bfloat16 sampled at the checkpoint's settings, 5 draws (200 generations)
bash "$PLAN" "$OUT/s_bf16.jsonl" --ids-file "$DEV" --arm SURPLUS --dtype bfloat16 --max-tokens 4096 \
    --sample --seed 20261101 --draws 5
