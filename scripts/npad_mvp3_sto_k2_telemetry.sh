#!/bin/bash
#SBATCH --job-name=mvp3-P0-k2-r2
#SBATCH --partition=intel-512
#SBATCH --qos=preempt
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=32
#SBATCH --hint=nomultithread
#SBATCH --mem=384G
#SBATCH --time=12:00:00
#SBATCH --no-requeue
#SBATCH --chdir=/home/vrrcelestino/model-agrologistic-mvp30
#SBATCH --output=/home/vrrcelestino/model-agrologistic-mvp30/mvp3-sto-k2-telemetry-r2-20261205/slurm-%j.out
#SBATCH --error=/home/vrrcelestino/model-agrologistic-mvp30/mvp3-sto-k2-telemetry-r2-20261205/slurm-%j.err
set -euo pipefail
umask 077
BASE=/home/vrrcelestino/model-agrologistic-mvp30
STAGE="$BASE/mvp3-sto-k2-telemetry-source-20261205-v1"
RUN="$BASE/mvp3-sto-k2-telemetry-r2-20261205"
BUNDLE="$BASE/mvp3-single-case-20261201-v2/inputs/normalized-v2"
PREVIOUS="$BASE/mvp3-results-20261201-v2/P0-sto-K1/ledger.json"
PY=/home/vrrcelestino/venv313_g14/bin/python
RECEIPT="$RUN/job.txt"
EFFECTIVE=951ee1310f4b09dae80d643b3e27726953a55a1b398a4a07067799407a1dd4d1
test "$(id -un)" = vrrcelestino

check() {
    (cd "$STAGE" && sha256sum -c SOURCE.sha256)
    printf '%s  %s\n' \
        4889bfee9928c86d91319edbbfca46c6be847f45898cae40f62f9b17c3861354 "$BUNDLE/manifest.json" \
        94627fd7ea218d55e507a9b7c03c08159d4bdd7adaad908d62a5d34e5215a0b0 "$PREVIOUS" |
        sha256sum -c -
    "$PY" -X utf8 -I -B -c '
import sys
sys.path.insert(0,sys.argv[1])
from scripts.run_mvp3_single_case import case_state
case_state({"mode":"sto","K":2,"previous_ledger":sys.argv[2]})
print("STO_K2_REPLICATION_CHECKED; NO_SOLVER")
' "$STAGE" "$PREVIOUS"
}

case "${1:-}" in
    check) check ;;
    submit)
        check
        [[ ! -e "$RECEIPT" && ! -e "$RUN/P0-sto-K2" ]]
        queue=$(squeue -h -r -u vrrcelestino -o '%i|%j')
        total=$(awk 'NF {n++} END {print n+0}' <<< "$queue")
        agro=$(awk -F'|' '$2 ~ /^mvp3-/ {n++} END {print n+0}' <<< "$queue")
        (( total < 10 && agro < 5 )) || { printf 'Queue: total=%s Agro=%s\n' "$total" "$agro"; exit 1; }
        mkdir -p "$RUN"
        script="$STAGE/scripts/npad_mvp3_sto_k2_telemetry.sh"
        env -u SBATCH_ACCOUNT -u SBATCH_REQUEUE sbatch --test-only "$script" worker
        (set -o noclobber
         env -u SBATCH_ACCOUNT -u SBATCH_REQUEUE sbatch --parsable "$script" worker > "$RECEIPT")
        cat "$RECEIPT"
        ;;
    worker)
        [[ "${SLURM_JOB_ID:-}" =~ ^[0-9]+$ && "${SLURM_CPUS_PER_TASK:-}" == 32 ]]
        [[ "${SLURM_JOB_PARTITION:-}" == intel-512 ]]
        check
        srun --ntasks=1 --cpus-per-task=32 --hint=nomultithread --cpu-bind=verbose \
            "$PY" -X utf8 -I -B "$STAGE/scripts/run_mvp3_single_case.py" run \
            --bundle "$BUNDLE" --population 215 --mode sto --K 2 --previous-ledger "$PREVIOUS" \
            --expected-effective-input-sha256 "$EFFECTIVE" --output "$RUN/P0-sto-K2" \
            --license-file /home/vrrcelestino/model-agrologistic/secrets/gurobi.lic \
            --resource-telemetry --ack MVP3_ONE_SCIENTIFIC_CASE
        ;;
    status|collect)
        job=$(cut -d';' -f1 "$RECEIPT")
        [[ "$job" =~ ^[0-9]+$ ]]
        fields=JobIDRaw,State,ExitCode,Elapsed,AllocCPUS,ReqMem,MaxRSS,NodeList
        if [[ "$1" == status ]]; then
            sacct -j "$job" --format="$fields"
            exit
        fi
        state=$(sacct -n -P -j "$job" --format=JobIDRaw,State | awk -F'|' -v j="$job" '$1==j {print $2}')
        case "$state" in
            COMPLETED|FAILED|TIMEOUT|OUT_OF_MEMORY|CANCELLED*|PREEMPTED|NODE_FAIL|BOOT_FAIL|DEADLINE) ;;
            *) printf 'Accounting has no terminal state: %s\n' "$state"; exit 1 ;;
        esac
        archive="$BASE/mvp3-P0-sto-K2-telemetry-r2-terminal-$job.tgz"
        if [[ -f "$archive" ]]; then sha256sum "$archive"; exit; fi
        evidence=$(mktemp -d "$RUN/collect-$job-XXXXXXXX")
        sacct -n -P -j "$job" --format="$fields" > "$evidence/accounting.txt"
        "$PY" -I -B "$STAGE/scripts/summarize_mvp3_resources.py" "$RUN/P0-sto-K2" \
            > "$evidence/resource-summary.json"
        items=(job.txt "${evidence##*/}")
        for item in P0-sto-K2 "slurm-$job.out" "slurm-$job.err"; do
            if [[ -e "$RUN/$item" ]]; then items+=("$item"); fi
        done
        # Prebuild the archive so an interruption cannot leave a terminal-looking file.
        tar -czf "$evidence/../${evidence##*/}.tgz" -C "$RUN" "${items[@]}"
        ln "$evidence/../${evidence##*/}.tgz" "$archive"
        sha256sum "$archive"
        ;;
    *) printf 'Usage: bash %s {check|submit|status|collect}\n' "$0"; exit 2 ;;
esac
