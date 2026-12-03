#!/bin/bash
# Human submission only: ONE P0 case, never a loop or an automatic next K.
#SBATCH --job-name=mvp3-P0
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=32
#SBATCH --hint=nomultithread
#SBATCH --mem=192G
#SBATCH --time=12:00:00
#SBATCH --partition=intel-256
#SBATCH --qos=preempt
#SBATCH --no-requeue
#SBATCH --chdir=/home/vrrcelestino/model-agrologistic-mvp30
#SBATCH --output=/home/vrrcelestino/model-agrologistic-mvp30/mvp3-results-20261201-v2/slurm-%j.out
#SBATCH --error=/home/vrrcelestino/model-agrologistic-mvp30/mvp3-results-20261201-v2/slurm-%j.err
set -euo pipefail
umask 077
BASE=/home/vrrcelestino/model-agrologistic-mvp30
STAGE="$BASE/mvp3-single-case-20261201-v2"
PY=/home/vrrcelestino/venv313_g14/bin/python
MODE=${1:?Choose det or sto}
K=${2:-1}
PREVIOUS=${3:-}
[[ "$MODE" = det || "$MODE" = sto ]]
[[ "$K" =~ ^[1-6]$ ]]
test "$(id -un)" = vrrcelestino
OUTPUT="$BASE/mvp3-results-20261201-v2/P0-$MODE-K$K"
test ! -e "$OUTPUT"
ARGS=()
if [[ -n "$PREVIOUS" ]]; then
    ARGS+=(--previous-ledger "$PREVIOUS")
fi
# No license export in the batch/parent: the Python-owned child selects it.
srun --cpus-per-task=32 --hint=nomultithread --cpu-bind=verbose \
    "$PY" -X utf8 -I -B "$STAGE/scripts/run_mvp3_single_case.py" run \
    --bundle "$STAGE/inputs/normalized-v2" --population 215 \
    --mode "$MODE" --K "$K" --output "$OUTPUT" \
    --license-file /home/vrrcelestino/model-agrologistic/secrets/gurobi.lic \
    --ack MVP3_ONE_SCIENTIFIC_CASE "${ARGS[@]}"
