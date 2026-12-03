#!/bin/bash
# Fixed human launch: DET90 -> STO90 -> DET95 -> STO95; ALL K1, NO higher K.
set -euo pipefail
umask 077
BASE=/home/vrrcelestino/model-agrologistic-mvp30
ENTRY="$BASE/mvp3-beta-frontier-20261202-v2"
RESULTS="$BASE/mvp3-beta-results-20261202-v2"
test "$(id -un)" = vrrcelestino
bash "$ENTRY/scripts/npad_mvp3_beta_manual.sh" check det P1 1
bash "$ENTRY/scripts/npad_mvp3_beta_manual.sh" check sto P1 1
bash "$ENTRY/scripts/npad_mvp3_beta_manual.sh" check det P2 1
bash "$ENTRY/scripts/npad_mvp3_beta_manual.sh" check sto P2 1
test ! -e "$RESULTS"
# v1 is a superseded preparation; never start this window over existing v1 jobs.
test ! -e "$BASE/mvp3-beta-results-20261202-v1"
QUEUE=$(squeue -h -r -u vrrcelestino -o '%i|%j')
TOTAL=$(printf '%s\n' "$QUEUE" | awk 'NF {n++} END {print n+0}')
AGRO=$(printf '%s\n' "$QUEUE" | awk -F'|' '$2 ~ /^mvp3-/ {n++} END {print n+0}')
if (( TOTAL + 4 > 10 || AGRO + 4 > 5 )); then
    printf 'Four queue slots needed: total=%s Agro=%s; no submission\n' "$TOTAL" "$AGRO"
    exit 1
fi
mkdir "$RESULTS"
LAST_JOB=
submit_one() {
    local MODE=$1 PROFILE=$2 PARTITION MEMORY
    local RECEIPT="$RESULTS/job-$PROFILE-$MODE-K1.txt"
    local DEPENDENCY=()
    if [[ -n "$LAST_JOB" ]]; then DEPENDENCY+=(--dependency="afterany:$LAST_JOB"); fi
    if [[ "$MODE" = det ]]; then PARTITION=intel-256; MEMORY=192G
    else PARTITION=intel-512; MEMORY=384G; fi
    (set -o noclobber
     env -u SBATCH_ACCOUNT -u SBATCH_REQUEUE -u SBATCH_DEPENDENCY sbatch \
        --parsable --no-requeue --nodes=1 --ntasks=1 --cpus-per-task=32 --time=12:00:00 \
        --partition="$PARTITION" --mem="$MEMORY" --job-name="mvp3-beta-$PROFILE-$MODE" \
        "${DEPENDENCY[@]}" --output="$RESULTS/slurm-%j.out" --error="$RESULTS/slurm-%j.err" \
        "$ENTRY/scripts/npad_mvp3_beta_job.sh" "$MODE" "$PROFILE" 1 > "$RECEIPT")
    local NEW_JOB
    NEW_JOB=$(cut -d';' -f1 "$RECEIPT")
    [[ "$NEW_JOB" =~ ^[0-9]+$ ]]
    printf 'SUBMITTED_ONCE; %s/%s/K1=%s; AFTERANY=%s\n' "$MODE" "$PROFILE" "$NEW_JOB" "${LAST_JOB:-none}"
    LAST_JOB=$NEW_JOB
}
submit_one det P1
submit_one sto P1
submit_one det P2
submit_one sto P2
printf 'FOUR_K1_JOBS_ONLY; NO_K2_QUEUED; NEVER_REPEAT_THIS_LAUNCH\n'
