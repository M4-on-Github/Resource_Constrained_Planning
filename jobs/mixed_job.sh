#!/bin/bash
# -----------------------------------------------------------------------------
# RCP, asset lists that also hold assets rated for the other three casualty
# types (data/corpus_mixed.jsonl, tools/mixed.py build). Exploratory, not
# registered. Everything but the ledger is the 8 to 9 November baseline run:
# the plan task, Stage A's setting (cal/v014/decoding.json), all 110 images.
#
# One job per run and ledger, each into its own file, so the eight plan jobs
# share nothing and run side by side. A draw's seed is set just before it is
# generated (rcp.infer.draw_seed), so the split changes no plan.
#
#   photo ARM   results/mixed_photo/plan_ARM.jsonl   the image attached
#   none  ARM   results/mixed_none/plan_ARM.jsonl    no image attached
#   probe       results/mixed_probe/v2_text_only.jsonl   the casualty question,
#               no image, SURPLUS ledger: does the requirement line alone still
#               name the state? (tools/photo.py's version 2, on the mixed ledger)
#
#   for run in photo none; do for arm in SURPLUS SUFFICIENT SCARCE INFEASIBLE; do
#     j=$(sbatch --parsable --exclude=pleiades-1-3 jobs/mixed_job.sh $run $arm)
#     sbatch --exclude=pleiades-1-3 --dependency=afterok:$j jobs/extract_job.sh \
#       results/mixed_$run/plan_$arm.jsonl results/mixed_$run/ex_plan_$arm \
#       glm4_32b v010 consecutive data/corpus_mixed.jsonl
#   done; done
#   sbatch --exclude=pleiades-1-3 --time=0:30:00 jobs/mixed_job.sh probe
#
# --resume is on (jobs/plan_job.sh), so a job that times out is resubmitted with
# the same line. Arguments after the ledger go to rcp.infer, and MIXED_OUT
# replaces results/ as the parent folder, for a trial:
#
#   MIXED_OUT=/data/$USER/rcp_trial sbatch --time=0:30:00 jobs/mixed_job.sh photo SURPLUS --limit 1
#
#SBATCH -p pleiades
#SBATCH --constraint=RTX6000ADA
#SBATCH --gpus=1
#SBATCH --cpus-per-task=8
#SBATCH --mem=64G
#SBATCH --time=12:00:00
#SBATCH -J rcp_mixed
#SBATCH --output=logs/rcp_mixed_%j.out
#SBATCH --error=logs/rcp_mixed_%j.err
# -----------------------------------------------------------------------------

set -euo pipefail

RUN="${1:?Usage: sbatch jobs/mixed_job.sh photo|none ARM [RCP_INFER_ARGS...]  or  probe [RCP_INFER_ARGS...]}"
shift

REPO="${SLURM_SUBMIT_DIR:-$(cd "$(dirname "$0")/.." && pwd)}"
cd "$REPO"
PLAN="$REPO/jobs/plan_job.sh"
PARENT="${MIXED_OUT:-results}"
DECODING="$REPO/cal/v014/decoding.json"
CORPUS="data/corpus_mixed.jsonl"

[ -f "$DECODING" ] || { echo "ERROR: $DECODING not found." >&2; exit 1; }
[ -f "$REPO/$CORPUS" ] || { echo "ERROR: $CORPUS not found; run tools/mixed.py build" >&2; exit 1; }
# The flags come from tools/v014.py, a pure function of decoding.json, run by the
# host's python3 before the container: the shell never parses JSON.
FLAGS="$(python3 "$REPO/tools/v014.py" flags "$DECODING")" || {
    echo "ERROR: tools/v014.py could not read $DECODING" >&2; exit 1; }
echo " Stage A setting: $FLAGS"

# $FLAGS unquoted on purpose: one word per flag. A later flag replaces an
# earlier one, so the probe's --max-tokens replaces the setting's.
case "$RUN" in
    photo|none)
        ARM="${1:?mixed_job.sh $RUN needs a ledger: SURPLUS, SUFFICIENT, SCARCE or INFEASIBLE}"
        shift
        [ "$RUN" = photo ] && PHOTO=real || PHOTO=none
        bash "$PLAN" "$PARENT/mixed_$RUN/plan_$ARM.jsonl" $FLAGS --corpus "$CORPUS" \
            --arm "$ARM" --photo "$PHOTO" "$@"
        ;;
    probe)
        bash "$PLAN" "$PARENT/mixed_probe/v2_text_only.jsonl" $FLAGS --corpus "$CORPUS" \
            --task probe_casualty --arm SURPLUS --max-tokens 64 --photo none "$@"
        ;;
    *)
        echo "ERROR: run must be 'photo', 'none' or 'probe', got '$RUN'" >&2; exit 1 ;;
esac
