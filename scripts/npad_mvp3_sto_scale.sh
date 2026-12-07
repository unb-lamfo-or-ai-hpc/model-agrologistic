#!/bin/bash
# Human-invoked Slurm chain for three one-case workers.
set -euo pipefail
umask 077
BASE=/home/vrrcelestino/model-agrologistic-mvp30
if [[ "${1:-}" == worker ]]; then
    # Slurm may run a copy of this script from its spool directory.
    STAGE=${3:?Absolute package directory required in the batch arguments}
else
    STAGE=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
fi
RUN="$BASE/mvp3-sto-scale-20261206-v2-results"
BUNDLE="$BASE/mvp3-single-case-20261201-v2/inputs/normalized-v2"
PY=/home/vrrcelestino/venv313_g14/bin/python
PARTITION=amd-3tb
DEFAULT_MEM_MIB=983040
CPUS=32
CASES=(300 400 500)
test "$(id -un)" = vrrcelestino

check_source() {
    (cd "$STAGE" && sha256sum -c --quiet SOURCE.sha256)
    printf '%s  %s\n' \
        4889bfee9928c86d91319edbbfca46c6be847f45898cae40f62f9b17c3861354 "$BUNDLE/manifest.json" |
        sha256sum -c -
}

job_for() {
    local job
    job=$(cut -d';' -f1 "$RUN/h$1/job.txt")
    [[ "$job" =~ ^[0-9]+$ ]]
    printf '%s\n' "$job"
}

submit_scale() {
    local n=$1
    shift
    env -u SBATCH_ACCOUNT -u SBATCH_REQUEUE sbatch \
        --partition="$PARTITION" --qos=preempt --nodes=1 --ntasks=1 \
        --cpus-per-task="$CPUS" --hint=nomultithread --mem="${mem_mib}M" --time=12:00:00 \
        --no-requeue --chdir="$BASE" --job-name="mvp3-sto-h$n" \
        --output="$RUN/h$n/slurm-%j.out" --error="$RUN/h$n/slurm-%j.err" \
        "$@" "$STAGE/scripts/npad_mvp3_sto_scale.sh" worker "$n" "$STAGE"
}

case "${1:-}" in
    check)
        check_source
        "$PY" -I -B -c '
import json, sys
from importlib.metadata import version
assert sys.version_info[:2] == (3,13) and version("gurobipy") == "14.0.0"
data=json.load(open(sys.argv[1],encoding="utf-8"))
assert all(data[str(n)]["case"] == {
    "population":n,"mode":"sto","profile":"P0","K":4,"role":"fixed_K_comparison",
    "beta":None,"alpha":None,
} for n in (300,400,500))
print("THREE_STO_K4_CASES_CHECKED; NO_SOLVER")
' "$STAGE/qualifications.json"
        sinfo -N -p "$PARTITION" -o '%N|%a|%c|%m|%t'
        ;;
    submit)
        mem_mib=${2:-$DEFAULT_MEM_MIB}
        [[ "$mem_mib" =~ ^[1-9][0-9]*$ ]]
        bash "$STAGE/scripts/npad_mvp3_sto_scale.sh" check
        test -r /home/vrrcelestino/model-agrologistic/secrets/gurobi.lic
        queue=$(squeue -h -r -u vrrcelestino -o '%i|%j')
        total=$(awk 'NF {n++} END {print n+0}' <<< "$queue")
        agro=$(awk -F'|' '$2 ~ /^mvp3-/ {n++} END {print n+0}' <<< "$queue")
        (( total + 3 <= 10 && agro + 3 <= 5 )) || {
            printf 'Queue budget for 3 more jobs: total=%s Agro=%s\n' "$total" "$agro" >&2
            exit 1
        }
        printf 'Requested memory per node: %s MiB\n' "$mem_mib"
        submit_scale 300 --test-only
        # Exclusive results directory avoids another start, including after partial submission.
        mkdir "$RUN"
        printf 'partition=%s\nrequested_memory_mib=%s\nrequested_cpus=%s\n' \
            "$PARTITION" "$mem_mib" "$CPUS" > "$RUN/allocation-request.txt"
        for n in "${CASES[@]}"; do mkdir "$RUN/h$n"; done
        (set -o noclobber; submit_scale 300 --parsable --hold > "$RUN/h300/job.txt")
        j300=$(job_for 300)
        printf 'h300=%s held\n' "$j300"
        (set -o noclobber
         submit_scale 400 --parsable --dependency="afterany:$j300" > "$RUN/h400/job.txt")
        j400=$(job_for 400)
        printf 'h400=%s afterany:%s\n' "$j400" "$j300"
        (set -o noclobber
         submit_scale 500 --parsable --dependency="afterany:$j400" > "$RUN/h500/job.txt")
        j500=$(job_for 500)
        printf 'h500=%s afterany:%s\n' "$j500" "$j400"
        scontrol release "$j300"
        printf 'CHAIN_SUBMITTED; h300=%s h400=%s h500=%s\n' "$j300" "$j400" "$j500"
        ;;
    worker)
        trap 'printf "MVP3_WORKER_FAILED line=%s exit=%s\n" "$LINENO" "$?" >&2' ERR
        n=${2:?Population required}
        [[ "$n" =~ ^[345]00$ && "${SLURM_JOB_ID:-}" =~ ^[0-9]+$ ]]
        printf 'MVP3_BATCH job=%s stage=%s requested_cpus=%s slurm_cpus_per_task=%s\n' \
            "$SLURM_JOB_ID" "$STAGE" "$CPUS" "${SLURM_CPUS_PER_TASK:-unset}"
        [[ "$STAGE" == /* && "${SLURM_JOB_PARTITION:-}" == "$PARTITION" ]]
        [[ "$(job_for "$n")" == "$SLURM_JOB_ID" ]]
        check_source
        unset GRB_LICENSE_FILE
        srun --ntasks=1 --cpus-per-task="$CPUS" --hint=nomultithread --cpu-bind=verbose \
            "$PY" -X utf8 -I -B "$STAGE/scripts/run_mvp3_scale_case.py" run \
            --bundle "$BUNDLE" --qualification "$STAGE/qualifications.json" \
            --population "$n" --cpus "$CPUS" --output "$RUN/h$n/P0-sto-K4" \
            --license-file /home/vrrcelestino/model-agrologistic/secrets/gurobi.lic \
            --ack MVP3_STO_P0_K4_ONE_SCALE_CASE
        ;;
    status)
        jobs=()
        for n in "${CASES[@]}"; do
            if [[ -s "$RUN/h$n/job.txt" ]]; then
                job=$(job_for "$n")
                printf 'h%s job=%s\n' "$n" "$job"
                jobs+=("$job")
            fi
        done
        (( ${#jobs[@]} > 0 )) || { printf 'No receipt found.\n'; exit 1; }
        ids=$(IFS=,; printf '%s' "${jobs[*]}")
        squeue -j "$ids" -o '%.18i %.20j %.12T %.12M %R' || true
        sacct -j "$ids" --units=M \
            --format=JobID,JobName,State,Elapsed,ExitCode,AllocCPUS,ReqMem,MaxRSS,NodeList
        ;;
    collect)
        n=${2:?Population required}
        [[ "$n" =~ ^[345]00$ ]]
        job=$(job_for "$n")
        archive="$BASE/mvp3-h$n-P0-sto-K4-v2-terminal-$job.tgz"
        bash "$STAGE/scripts/npad_collect_mvp3_case.sh" "$RUN/h$n" P0-sto-K4 "$archive" \
            "$PY" "$STAGE/scripts/summarize_mvp3_resources.py" "$job"
        printf 'Download via MobaXterm: %s\n' "$archive"
        ;;
    *)
        printf 'Usage: bash %s {check|submit [MEM_MIB]|status|collect 300|collect 400|collect 500}\n' \
            "$0"
        exit 2
        ;;
esac
