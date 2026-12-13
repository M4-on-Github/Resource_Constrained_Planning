#!/bin/bash
# ─────────────────────────────────────────────────────────────────────────────
# RCP extraction — one SLURM job, one vLLM load, the whole run.
#
# Takes a JSONL of planner generations ({scenario_id, arm, prose}) and writes
# extracted.jsonl: one ExtractedPlan plus its trace per generation (plan.md
# §6.3). The validator is then a laptop job — it never sees prose.
#
# Deliberately NOT a SLURM array, unlike P9's stage 1. P9 arrayed over runs
# because each task was a separate plan folder; here the whole corpus is 440
# generations against one model, and loading a 32B GPTQ checkpoint costs more
# than scoring every prompt in it. One load, one batch, prefix caching on.
#
# Reuses P9's container and GLM-4-32B weights, so there is nothing to build and
# nothing to download — see plan_adequacy_calibrate_job.sh's header.
#
#   sbatch jobs/extract_job.sh generations.jsonl results/extract_v1
#   sbatch jobs/extract_job.sh cal/d11/gen_sample.jsonl cal/d11/ex_d11 glm4_32b d11
#
# The 4th argument picks the extractor's question set (rcp/extract_llm.VARIANTS):
# v010, the study's, by default; d11 is D11's per-asset-role candidate.
#
#SBATCH -p pleiades
#SBATCH --constraint=RTX6000ADA
#SBATCH --gpus=1
#SBATCH --cpus-per-task=8
#SBATCH --mem=64G
#SBATCH --time=2:00:00
#SBATCH -J rcp_extract
#SBATCH --output=logs/rcp_extract_%j.out
#SBATCH --error=logs/rcp_extract_%j.err
# ─────────────────────────────────────────────────────────────────────────────

set -euo pipefail

INPUT="${1:?Usage: sbatch jobs/extract_job.sh INPUT_JSONL [OUT_DIR] [MODEL_KEY] [EXTRACTOR] [LOOP_CUT] [CORPUS]}"
# Defaults to a sibling of the input, named after it: results/gen_blind.jsonl ->
# results/ex_gen_blind/. Derived rather than required because the pairing is the
# thing that matters -- rcp.compare takes two extraction directories, and the one
# mistake worth engineering out is extracting two conditions into the same
# directory, where the second silently overwrites the first.
OUT_DIR="${2:-$(dirname "$INPUT")/ex_$(basename "$INPUT" .jsonl)}"
MODEL="${3:-glm4_32b}"
EXTRACTOR="${4:-v010}"
# first = D9's cut (v0.10); consecutive = plan_v014.md sec. 5.2, Stage B's (sampled plans)
LOOP_CUT="${5:-first}"
# The frozen corpus the plans were written against; rcp.extract refuses a plan
# whose ledger is not that corpus's (data/corpus_mixed.jsonl for the mixed runs).
CORPUS="${6:-data/corpus.jsonl}"

REPO="${SLURM_SUBMIT_DIR:-$(cd "$(dirname "$0")/.." && pwd)}"
# Every user-writable path lives under /data/$USER; /data/shared is read-only.
DATA_DIR="/data/$USER"

# ── Resolve model directory — same checkpoint and path as P9 ──────────────
case "$MODEL" in
    glm4_32b) MODEL_DIR="$DATA_DIR/glm-4-32b-0414-gptq" ;;
    *) echo "ERROR: unknown model key '$MODEL' (expected glm4_32b)" >&2; exit 1 ;;
esac

SIF="$DATA_DIR/castor_judge.sif"
for required in "$MODEL_DIR" "$REPO/rcp" "$REPO/prompts"; do
    [ -d "$required" ] || { echo "ERROR: missing directory: $required" >&2; exit 1; }
done
[ -f "$SIF" ] || { echo "ERROR: $SIF not found — build it from Eval_CASTOR/containers/build_judge_container.sh" >&2; exit 1; }
[ -f "$INPUT" ] || { echo "ERROR: input generations not found: $INPUT" >&2; exit 1; }

mkdir -p "$OUT_DIR"

# ── Container digest, for the run's environment record (rcp/envinfo.py) ──────
# Hashed on the host because the container cannot see its own image file.
# Cached beside the SIF and reused while the SIF is older than the cache, so a
# multi-GB image is hashed once per rebuild rather than once per job.
SIF_SHA_CACHE="$DATA_DIR/.cache/$(basename "$SIF").sha256"
mkdir -p "$(dirname "$SIF_SHA_CACHE")"
if [ ! -s "$SIF_SHA_CACHE" ] || [ "$SIF" -nt "$SIF_SHA_CACHE" ]; then
    sha256sum "$SIF" | cut -d' ' -f1 > "$SIF_SHA_CACHE"
fi
SIF_SHA="$(cat "$SIF_SHA_CACHE")"

# ── Code version, for the same record ─────────────────────────────────────────
# SLURM snapshots this script at submission but the Python is read when the job
# starts, so this is the commit the job actually runs.
GIT_COMMIT="$(git -C "$REPO" rev-parse HEAD 2>/dev/null || echo unknown)"
GIT_DIRTY="$(git -C "$REPO" status --porcelain 2>/dev/null | grep -q . && echo yes || echo no)"

echo "==========================================="
echo " RCP extraction (plan.md sec. 6.3)"
echo " Model     : $MODEL"
echo " Model dir : $MODEL_DIR"
echo " Extractor : $EXTRACTOR"
echo " Loop cut  : $LOOP_CUT"
echo " Corpus    : $CORPUS"
echo " Input     : $INPUT"
echo " Output    : $OUT_DIR/extracted.jsonl"
echo " Container : $SIF ($SIF_SHA)"
echo " Commit    : $GIT_COMMIT (dirty: $GIT_DIRTY)"
echo " Job ID    : ${SLURM_JOB_ID:-none}"
echo " Node      : $(hostname)"
echo " Started   : $(date)"
echo "==========================================="

# uuid and bus id name the physical card, so a GPU fault can be tied to one
nvidia-smi --query-gpu=name,memory.total,driver_version,uuid,pci.bus_id --format=csv,noheader || true

apptainer exec \
    --containall \
    --nv \
    --pwd "$REPO" \
    --bind /tmp:/tmp \
    --bind "$REPO:$REPO" \
    --bind "$DATA_DIR:$DATA_DIR" \
    --env USER="$USER" \
    --env HOME="$HOME" \
    --env PYTHONUNBUFFERED=1 \
    --env PYTHONPATH="$REPO" \
    --env HF_HOME="$DATA_DIR/.cache/huggingface" \
    --env HF_HUB_DISABLE_PROGRESS_BARS=1 \
    --env RCP_CONTAINER="$SIF" \
    --env RCP_CONTAINER_SHA256="$SIF_SHA" \
    --env RCP_GIT_COMMIT="$GIT_COMMIT" \
    --env RCP_GIT_DIRTY="$GIT_DIRTY" \
    --env SLURM_JOB_ID="${SLURM_JOB_ID:-}" \
    --env CUDA_VISIBLE_DEVICES="${CUDA_VISIBLE_DEVICES:-0}" \
    "$SIF" \
    python3 -m rcp.extract \
        --model-dir "$MODEL_DIR" \
        --input     "$INPUT" \
        --out       "$OUT_DIR" \
        --extractor "$EXTRACTOR" \
        --loop-cut  "$LOOP_CUT" \
        --corpus    "$CORPUS"

EXIT_CODE=$?
echo "==========================================="
if [ $EXIT_CODE -eq 0 ]; then
    echo " RCP extraction complete : $(date)"
else
    echo " RCP extraction FAILED (exit $EXIT_CODE) : $(date)" >&2
fi
echo "==========================================="
exit $EXIT_CODE
