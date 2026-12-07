#!/bin/bash
# Human commands only; checks consume no solve. No retry or automatic next case.
set -euo pipefail
umask 077
BASE=/home/vrrcelestino/model-agrologistic-mvp30
ENTRY="$BASE/mvp3-beta-frontier-20261202-v2"
STAGE="$BASE/mvp3-single-case-20261201-v2"
RESULTS="$BASE/mvp3-beta-results-20261202-v2"
PY=/home/vrrcelestino/venv313_g14/bin/python
ACTION=${1:?Choose check, submit, status or collect}
MODE=${2:?Choose det or sto}
PROFILE=${3:?Choose P1 or P2}
K=${4:?Choose K1 or K2}
PREVIOUS=${5:-}
[[ "$MODE" = det || "$MODE" = sto ]]
[[ "$PROFILE" = P1 || "$PROFILE" = P2 ]]
[[ "$K" = 1 || "$K" = 2 ]]
test "$(id -un)" = vrrcelestino
CASE="$PROFILE-$MODE-K$K"
RECEIPT="$RESULTS/job-$CASE.txt"
ARGS=()
if [[ -n "$PREVIOUS" ]]; then ARGS+=(--previous "$PREVIOUS")
elif [[ "$K" = 1 ]]; then ARGS+=(--initial-four); fi
case "$ACTION" in
check)
    "$PY" -X utf8 -I -B "$ENTRY/scripts/run_mvp3_beta_frontier.py" check \
        --stage "$STAGE" --reference "$BASE/mvp3-results-20261201-v2/P0-$MODE-K4" \
        --mode "$MODE" --profile "$PROFILE" --K "$K" "${ARGS[@]}"
    ;;
submit)
    # Researcher authorized this experiment family; each submission remains manual.
    bash "$ENTRY/scripts/npad_mvp3_beta_manual.sh" check "$MODE" "$PROFILE" "$K" "$PREVIOUS"
    mkdir -p "$RESULTS"
    test ! -e "$RECEIPT"
    test ! -e "$RESULTS/$CASE"
    QUEUE=$(squeue -h -r -u vrrcelestino -o '%i|%j')
    TOTAL=$(printf '%s\n' "$QUEUE" | awk 'NF {n++} END {print n+0}')
    AGRO=$(printf '%s\n' "$QUEUE" | awk -F'|' '$2 ~ /^mvp3-/ {n++} END {print n+0}')
    if (( TOTAL >= 10 || AGRO >= 5 )); then
        printf 'Job budget reached: total=%s Agro=%s; no submission\n' "$TOTAL" "$AGRO"
        exit 1
    fi
    if [[ "$MODE" = det ]]; then PARTITION=intel-256; MEMORY=192G
    else PARTITION=intel-512; MEMORY=384G; fi
    (set -o noclobber
     env -u SBATCH_ACCOUNT -u SBATCH_REQUEUE sbatch --parsable --no-requeue \
        --nodes=1 --ntasks=1 --cpus-per-task=32 --time=12:00:00 \
        --partition="$PARTITION" --mem="$MEMORY" --job-name="mvp3-beta-$PROFILE-$MODE" \
        --output="$RESULTS/slurm-%j.out" --error="$RESULTS/slurm-%j.err" \
        "$ENTRY/scripts/npad_mvp3_beta_job.sh" "$MODE" "$PROFILE" "$K" "$PREVIOUS" > "$RECEIPT")
    printf 'SUBMITTED_ONCE; receipt=%s; job=' "$RECEIPT"
    cat "$RECEIPT"
    ;;
status|collect)
    JOB=$(cut -d';' -f1 "$RECEIPT")
    [[ "$JOB" =~ ^[0-9]+$ ]]
    if [[ "$ACTION" = status ]]; then
        sacct -j "$JOB" --format=JobID,State,Elapsed,ExitCode,MaxRSS,AllocCPUs,ReqMem,NodeList
        exit 0
    fi
    STATE=$(sacct -n -P -j "$JOB" --format=JobIDRaw,State | awk -F'|' -v j="$JOB" '$1==j {print $2; exit}')
    case "$STATE" in
        COMPLETED|FAILED|TIMEOUT|OUT_OF_MEMORY|CANCELLED*|PREEMPTED|NODE_FAIL|BOOT_FAIL|DEADLINE) ;;
        *) printf 'Not terminal or accounting pending: %s\n' "$STATE"; exit 1 ;;
    esac
    ACCOUNTING="accounting-$CASE-beta-terminal-$JOB.txt"
    ARCHIVE="$BASE/mvp3-$CASE-beta-v2-terminal-$JOB.tgz"
    test ! -e "$RESULTS/$ACCOUNTING"
    test ! -e "$ARCHIVE"
    (set -o noclobber
     sacct -n -P -j "$JOB" --format=JobIDRaw,State,ExitCode,Elapsed,AllocCPUS,ReqMem,MaxRSS,NodeList > "$RESULTS/$ACCOUNTING")
    ITEMS=("job-$CASE.txt" "$ACCOUNTING")
    for item in "$CASE" "slurm-$JOB.out" "slurm-$JOB.err"; do
        if [[ -e "$RESULTS/$item" ]]; then ITEMS+=("$item"); fi
    done
    (set -o noclobber
     tar -czf - -C "$RESULTS" "${ITEMS[@]}" > "$ARCHIVE")
    sha256sum "$ARCHIVE"
    printf 'Download via MobaXterm: %s\n' "$ARCHIVE"
    ;;
*) printf 'Unknown action\n'; exit 1 ;;
esac
