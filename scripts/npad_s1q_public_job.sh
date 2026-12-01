#!/bin/bash
# Human-submitted PUBLIC qualification only. No input path, arrays or retries.
#SBATCH --job-name=s1q-public
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=4
#SBATCH --hint=nomultithread
#SBATCH --mem=4G
#SBATCH --time=00:46:00
#SBATCH --export=NONE
#SBATCH --chdir=/home/vrrcelestino/model-agrologistic-mvp30
#SBATCH --output=/home/vrrcelestino/model-agrologistic-mvp30/.mvp3-s1q-public-20261130-v2/slurm-%j.out
#SBATCH --error=/home/vrrcelestino/model-agrologistic-mvp30/.mvp3-s1q-public-20261130-v2/slurm-%j.err

set -euo pipefail
umask 077
CLAIM=${1:?Prepared public claim absolute path required}
PLAN=${2:?Reviewed plan SHA-256 required}
[[ "$CLAIM" = /home/vrrcelestino/model-agrologistic-mvp30/.mvp3-s1q-public-20261130-v2 ]]
[[ "$PLAN" =~ ^[0-9a-f]{64}$ ]]
[[ "${SLURM_JOB_ID:-}" =~ ^[0-9]+$ ]]
[[ "${SLURM_CPUS_PER_TASK:-}" = 4 ]]
PY=/home/vrrcelestino/venv313_g14/bin/python
WORKER="$CLAIM/source/scripts/qualify_s1q_native.py"
test -x "$PY"
test -f "$WORKER"
test ! -e "$CLAIM/started.json"
test -d "$CLAIM/tmp" && test -d "$CLAIM/cache"
export TMPDIR="$CLAIM/tmp" XDG_CACHE_HOME="$CLAIM/cache"
export PYTHONDONTWRITEBYTECODE=1 PYTHONNOUSERSITE=1

# GRB_LICENSE_FILE is not exported here; only the Python-owned child selects it.
result=0
srun --export=ALL --hint=nomultithread --cpu-bind=verbose "$PY" -X utf8 -B -I "$WORKER" execute \
    --claim "$CLAIM" --plan-sha256 "$PLAN" \
    --ack S1Q_PUBLIC_ONLY_16_NATIVE_16_GUARDS_ONCE_NO_H215_HPC_MERGE || result=$?

if test -f "$CLAIM/terminal.json"; then
    "$PY" -X utf8 -B -I "$WORKER" collect --claim "$CLAIM" --plan-sha256 "$PLAN" \
        || result=1
else
    printf 'NO_TERMINAL_RECEIPT; INSPECT_START_AND_SCHEDULER; NEVER_AUTOMATICALLY_RESUBMIT\n'
    result=1
fi
exit "$result"
