#!/bin/bash
# One manually admitted beta/K case, never a K sweep or an automatic follow-on.
#SBATCH --job-name=mvp3-beta
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=32
#SBATCH --hint=nomultithread
#SBATCH --time=12:00:00
#SBATCH --qos=preempt
#SBATCH --no-requeue
#SBATCH --chdir=/home/vrrcelestino/model-agrologistic-mvp30
set -euo pipefail
umask 077
BASE=/home/vrrcelestino/model-agrologistic-mvp30
ENTRY="$BASE/mvp3-beta-frontier-20261202-v2"
STAGE="$BASE/mvp3-single-case-20261201-v2"
PY=/home/vrrcelestino/venv313_g14/bin/python
MODE=${1:?Choose det or sto}
PROFILE=${2:?Choose P1 or P2}
K=${3:?Choose K1 or K2}
PREVIOUS=${4:-}
[[ "$MODE" = det || "$MODE" = sto ]]
[[ "$PROFILE" = P1 || "$PROFILE" = P2 ]]
[[ "$K" = 1 || "$K" = 2 ]]
test "$(id -un)" = vrrcelestino
ARGS=()
if [[ -n "$PREVIOUS" ]]; then ARGS+=(--previous "$PREVIOUS")
elif [[ "$K" = 1 ]]; then ARGS+=(--initial-four); fi
env -u GRB_LICENSE_FILE srun --cpus-per-task=32 --hint=nomultithread --cpu-bind=verbose \
    "$PY" -X utf8 -I -B "$ENTRY/scripts/run_mvp3_beta_frontier.py" run \
    --stage "$STAGE" --reference "$BASE/mvp3-results-20261201-v2/P0-$MODE-K4" \
    --mode "$MODE" --profile "$PROFILE" --K "$K" \
    --output "$BASE/mvp3-beta-results-20261202-v2/$PROFILE-$MODE-K$K" \
    --license-file /home/vrrcelestino/model-agrologistic/secrets/gurobi.lic \
    --ack MVP3_ONE_BETA_FRONTIER_CASE "${ARGS[@]}"
