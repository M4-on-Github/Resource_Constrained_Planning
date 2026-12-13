#!/bin/bash
# -----------------------------------------------------------------------------
# RCP, does the planner need the photograph? Two stages, one job each, each into
# its own folder. Exploratory, not registered. Both run at Stage A's setting
# (cal/v014/decoding.json), on all 110 images.
#
#   probe  results/photo_probe/   one question, which casualty state is this,
#          on the SURPLUS ledger, in four versions (tools/photo.py VERSIONS):
#            v1_photo_only   own image, no requirement line and no ledger
#            v2_text_only    no image, full text
#            v3_both         own image, full text
#            v4_swapped      another state's image (data/photo_swap.csv), full text
#          4 x 110 x 5 draws = 2200 short answers, about an hour.
#
#   none   results/photo_none/baseline_plan.jsonl: v0.10's plan task with no
#          image attached, the text word for word that of
#          results/v014_all/baseline_plan.jsonl. 110 x 4 arms x 5 draws = 2200
#          plans, about 12 hours. Scored as that run was:
#
#   sbatch --exclude=pleiades-1-3 --time=4:00:00 jobs/photo_job.sh probe
#   sbatch --exclude=pleiades-1-3 jobs/photo_job.sh none
#   sbatch --exclude=pleiades-1-3 --dependency=afterok:<none job> jobs/extract_job.sh results/photo_none/baseline_plan.jsonl results/photo_none/ex_baseline_plan glm4_32b v010 consecutive
#
# --resume is on (jobs/plan_job.sh), so a job that times out is resubmitted with
# the same line. Arguments after the stage go to every rcp.infer call, and
# PHOTO_OUT replaces results/ as the parent folder, for a trial that must not
# land in the run's own folder:
#
#   PHOTO_OUT=/data/$USER/rcp_trial sbatch --time=0:30:00 jobs/photo_job.sh probe --limit 2
#
#SBATCH -p pleiades
#SBATCH --constraint=RTX6000ADA
#SBATCH --gpus=1
#SBATCH --cpus-per-task=8
#SBATCH --mem=64G
#SBATCH --time=20:00:00
#SBATCH -J rcp_photo
#SBATCH --output=logs/rcp_photo_%j.out
#SBATCH --error=logs/rcp_photo_%j.err
# -----------------------------------------------------------------------------
set -euo pipefail

STAGE="${1:?Usage: sbatch jobs/photo_job.sh probe|none [RCP_INFER_ARGS...]}"
shift
case "$STAGE" in probe|none) ;; *)
    echo "ERROR: stage must be 'probe' or 'none', got '$STAGE'" >&2; exit 1 ;; esac

REPO="${SLURM_SUBMIT_DIR:-$(cd "$(dirname "$0")/.." && pwd)}"
cd "$REPO"
PLAN="$REPO/jobs/plan_job.sh"
PARENT="${PHOTO_OUT:-results}"
DECODING="$REPO/cal/v014/decoding.json"

[ -f "$DECODING" ] || { echo "ERROR: $DECODING not found." >&2; exit 1; }
# The flags come from tools/v014.py, a pure function of decoding.json, run by the
# host's python3 before the container: the shell never parses JSON.
FLAGS="$(python3 "$REPO/tools/v014.py" flags "$DECODING")" || {
    echo "ERROR: tools/v014.py could not read $DECODING" >&2; exit 1; }
echo " Stage A setting: $FLAGS"

# $FLAGS unquoted on purpose: one word per flag. A later flag replaces an
# earlier one, so the probe's --max-tokens replaces the setting's.
case "$STAGE" in
    probe)
        OUT="$PARENT/photo_probe"
        [ -f "$REPO/data/photo_swap.csv" ] || {
            echo "ERROR: data/photo_swap.csv not found; run tools/photo.py pair" >&2; exit 1; }
        ask() {  # ask FILE PHOTO CONDITION [RCP_INFER_ARGS...]
            local file="$1" photo="$2" condition="$3"; shift 3
            bash "$PLAN" "$OUT/$file" $FLAGS --task probe_casualty --arm SURPLUS \
                --max-tokens 64 --photo "$photo" --condition "$condition" "$@"
        }
        ask v1_photo_only.jsonl real image_only "$@"
        ask v2_text_only.jsonl  none blind      "$@"
        ask v3_both.jsonl       real blind      "$@"
        ask v4_swapped.jsonl    swap blind      "$@"
        ;;
    none)
        OUT="$PARENT/photo_none"
        bash "$PLAN" "$OUT/baseline_plan.jsonl" $FLAGS --photo none "$@"
        ;;
esac
