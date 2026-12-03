#!/bin/bash
# ONE manually selected policy case; resources are supplied by the submit command.
#SBATCH --job-name=mvp3-policy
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
ENTRY="$BASE/mvp3-policy-entry-20261202-v1"
STAGE="$BASE/mvp3-single-case-20261201-v2"
PY=/home/vrrcelestino/venv313_g14/bin/python
MODE=${1:?Choose det or sto}
PROFILE=${2:?Choose P3 or P4}
[[ "$MODE" = det || "$MODE" = sto ]]
[[ "$PROFILE" = P3 || "$PROFILE" = P4 ]]
test "$(id -un)" = vrrcelestino
env -u GRB_LICENSE_FILE srun --cpus-per-task=32 --hint=nomultithread --cpu-bind=verbose \
    "$PY" -X utf8 -I -B "$ENTRY/scripts/run_mvp3_policy_case.py" run \
    --stage "$STAGE" --reference "$BASE/mvp3-results-20261201-v2/P0-$MODE-K4" \
    --mode "$MODE" --profile "$PROFILE" \
    --output "$BASE/mvp3-policy-results-20261202-v1/$PROFILE-$MODE-K4" \
    --license-file /home/vrrcelestino/model-agrologistic/secrets/gurobi.lic \
    --ack MVP3_ONE_POLICY_CASE_K4
