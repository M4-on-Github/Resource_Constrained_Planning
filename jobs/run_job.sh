#!/bin/bash
# -----------------------------------------------------------------------------
# RCP, one run through the interface (rcp/api.py), into one folder.
#
# The plan is the product, so the default stops there. Reading the plans and
# judging them are two further stages, each asked for by a flag:
#
#   sbatch jobs/run_job.sh OUT_DIR                 # plans only
#   sbatch jobs/run_job.sh OUT_DIR --extract       # and the scoring model's reading
#   sbatch jobs/run_job.sh OUT_DIR --validate      # and the validator's judgement
#
#   OUT_DIR/plans.jsonl                 stage 1, planner container, GPU
#   OUT_DIR/ex_plans/extracted.jsonl    stage 2, scoring container, GPU
#   OUT_DIR/results.jsonl               stage 3, arithmetic
#
# --validate implies --extract: the validator reads the extraction, never the
# plan text. The flags are here and not on a Python call because the planner and
# the scoring model need different containers (jobs/plan_job.sh says why), and
# only a script can change container between stages. The stages run one after
# another on the one card.
#
# Other options, before any "--":
#   --config NAME   a preset of rcp/api.py (default: latest)
#   --dry-run       print the commands and stop; needs no GPU
# Everything after "--" goes to rcp.infer verbatim, to narrow the run:
#
#   sbatch jobs/run_job.sh results/try1 --validate -- --limit 2 --arm SCARCE
#
# Settings come from the preset through `python -m rcp.api flags`, so this script
# holds none. Stage 1 resumes: resubmit the same line after a timeout and it
# continues from the plans already written. Stage 2 is skipped if its file is
# already there. Stage 3 is rewritten every time. Read the folder back with
# api.load(OUT_DIR).
#
# The time limit suits a small run; a whole corpus at five draws took 12 to 15
# hours for the plans alone, so pass --time to sbatch for that.
#
#SBATCH -p pleiades
#SBATCH --constraint=RTX6000ADA
#SBATCH --gpus=1
#SBATCH --cpus-per-task=8
#SBATCH --mem=64G
#SBATCH --time=4:00:00
#SBATCH -J rcp_run
#SBATCH --output=logs/rcp_run_%j.out
#SBATCH --error=logs/rcp_run_%j.err
# -----------------------------------------------------------------------------
set -euo pipefail

USAGE="Usage: sbatch jobs/run_job.sh OUT_DIR [--extract] [--validate] [--config NAME] [--dry-run] [-- RCP_INFER_ARGS...]"
OUT="${1:?$USAGE}"
shift
case "$OUT" in -*) echo "ERROR: the first argument is the output folder, got '$OUT'" >&2
                   echo "$USAGE" >&2; exit 1 ;; esac

EXTRACT=no; VALIDATE=no; CONFIG=latest; DRY=no
while [ $# -gt 0 ]; do
    case "$1" in
        --extract)  EXTRACT=yes ;;
        --validate) VALIDATE=yes; EXTRACT=yes ;;
        --config)   CONFIG="${2:?--config needs a preset name}"; shift ;;
        --dry-run)  DRY=yes ;;
        --)         shift; break ;;
        *) echo "ERROR: unknown option '$1'. Arguments for rcp.infer go after '--'." >&2
           echo "$USAGE" >&2; exit 1 ;;
    esac
    shift
done
# What is left in "$@" is rcp.infer's.

REPO="${SLURM_SUBMIT_DIR:-$(cd "$(dirname "$0")/.." && pwd)}"
cd "$REPO"
DATA_DIR="/data/$USER"
SIF="$DATA_DIR/castor_qwen.sif"
[ -f "$SIF" ] || { echo "ERROR: $SIF not found." >&2; exit 1; }

# The interface's command line, in the planner container without a GPU: the
# host's python3 is too old to import rcp.
api() {
    apptainer exec --containall --pwd "$REPO" --bind /tmp:/tmp --bind "$REPO:$REPO" \
        --env PYTHONPATH="$REPO" "$SIF" python3 -m rcp.api "$@"
}

PLAN_FLAGS="$(api flags plan --config "$CONFIG")" || {
    echo "ERROR: could not read preset '$CONFIG' from rcp/api.py" >&2; exit 1; }
EX_FLAGS="$(api flags extract --config "$CONFIG")"
# "--extractor X --loop-cut Y" -> the two positional arguments of extract_job.sh
set_ex() { EXTRACTOR="$2"; LOOP_CUT="$4"; }
set_ex $EX_FLAGS

PLANS="$OUT/plans.jsonl"
EX_DIR="$OUT/ex_plans"

echo "==========================================="
echo " RCP run through the interface"
echo " Folder    : $OUT"
echo " Preset    : $CONFIG"
echo " Stages    : plan$([ $EXTRACT = yes ] && echo ', extract')$([ $VALIDATE = yes ] && echo ', validate')"
echo " Planner   : $PLAN_FLAGS $*"
[ $EXTRACT = yes ] && echo " Reading   : $EX_FLAGS"
echo "==========================================="

if [ $DRY = yes ]; then
    echo "bash jobs/plan_job.sh $PLANS $PLAN_FLAGS $*"
    [ $EXTRACT = yes ]  && echo "bash jobs/extract_job.sh $PLANS $EX_DIR glm4_32b $EXTRACTOR $LOOP_CUT"
    [ $VALIDATE = yes ] && echo "python3 -m rcp.api validate $OUT"
    exit 0
fi

mkdir -p "$OUT" logs

# Stage 1: plans. $PLAN_FLAGS unquoted on purpose: one word per flag.
bash "$REPO/jobs/plan_job.sh" "$PLANS" $PLAN_FLAGS "$@"

# Stage 2: the scoring model's reading of every plan.
if [ $EXTRACT = yes ]; then
    if [ -s "$EX_DIR/extracted.jsonl" ]; then
        echo " $EX_DIR/extracted.jsonl is already there; extraction skipped."
    else
        bash "$REPO/jobs/extract_job.sh" "$PLANS" "$EX_DIR" glm4_32b "$EXTRACTOR" "$LOOP_CUT"
    fi
fi

# Stage 3: the validator. Arithmetic, no GPU.
if [ $VALIDATE = yes ]; then
    api validate "$OUT"
fi

echo " RCP run complete : $(date)"
