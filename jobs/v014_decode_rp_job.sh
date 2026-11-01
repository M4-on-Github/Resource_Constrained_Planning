#!/bin/bash
# -----------------------------------------------------------------------------
# RCP v0.14 Stage A2 (plan_v014.md): S-bf16 again with repetition_penalty 1.05
# in place of the checkpoint's. Run it only if `python3 tools/v014.py
# decode-report` says neither G-bf16 nor S-bf16 meets the rule; decode-report
# writes nothing until then, and decides on all three once this file is there.
# Same images, arm, seeds and cap as jobs/v014_decode_job.sh; jobs/plan_job.sh,
# with --resume on.
#
#   sbatch --exclude=pleiades-1-3 jobs/v014_decode_rp_job.sh
#
#SBATCH -p pleiades
#SBATCH --constraint=RTX6000ADA
#SBATCH --gpus=1
#SBATCH --cpus-per-task=8
#SBATCH --mem=64G
#SBATCH --time=8:00:00
#SBATCH -J rcp_v014_decode_rp
#SBATCH --output=logs/rcp_v014_decode_rp_%j.out
#SBATCH --error=logs/rcp_v014_decode_rp_%j.err
# -----------------------------------------------------------------------------

set -euo pipefail
REPO="${SLURM_SUBMIT_DIR:-$(cd "$(dirname "$0")/.." && pwd)}"
PLAN="$REPO/jobs/plan_job.sh"
OUT=results/v014_decode
DEV=cal/v014/dev_ids.txt

# S-bf16-rp: as S-bf16, repetition_penalty 1.05 (200 generations)
bash "$PLAN" "$OUT/s_bf16_rp.jsonl" --ids-file "$DEV" --arm SURPLUS --dtype bfloat16 --max-tokens 4096 \
    --sample --seed 20261101 --draws 5 --repetition-penalty 1.05
