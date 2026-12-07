#!/bin/bash
# Collect an existing terminal Slurm attempt. This script only queries accounting.
set -euo pipefail
umask 077
if (( $# != 6 )); then
    printf 'Usage: %s RUN_DIRECTORY CASE_DIRECTORY ARCHIVE PYTHON SUMMARIZER JOB_ID\n' "$0" >&2
    exit 2
fi
run=$1
case_name=$2
archive=$3
python=$4
summarizer=$5
job=$6
[[ "$job" =~ ^[0-9]+$ && "$case_name" =~ ^P[0-8]-(det|sto)-K[1-6]$ ]]
[[ "$(cut -d';' -f1 "$run/job.txt")" == "$job" ]]
if [[ -f "$archive" ]]; then
    sha256sum "$archive"
    exit
fi

fields=JobIDRaw,State%40,ExitCode,Elapsed,AllocCPUs,ReqMem,MaxRSS,NodeList,TotalCPU,UserCPU,SystemCPU
accounting=$(sacct -n -P -j "$job" --format="$fields")
if ! state=$(printf '%s\n' "$accounting" | awk -F'|' -v j="$job" '
    $1 == j {
        sub(/^[[:space:]]+/, "", $2)
        sub(/[[:space:]]+$/, "", $2)
        if ($2 != "") states[$2 SUBSEP $3] = $2
    }
    END {
        for (record in states) {
            state = states[record]
            count++
        }
        if (count != 1) exit 1
        print state
    }'); then
    printf 'Missing or conflicting allocation accounting for job %s\n' "$job" >&2
    exit 1
fi
case "$state" in
    COMPLETED|FAILED|TIMEOUT|OUT_OF_MEMORY|CANCELLED*|PREEMPTED|NODE_FAIL|BOOT_FAIL|DEADLINE) ;;
    *) printf 'Accounting has no terminal state: %s\n' "$state" >&2; exit 1 ;;
esac

evidence=$(mktemp -d "$run/collect-$job-XXXXXXXX")
printf '%s\n' "$accounting" > "$evidence/accounting.txt"
"$python" -X utf8 -I -B "$summarizer" "$run/$case_name" > "$evidence/resource-summary.json"
items=(job.txt "${evidence##*/}")
for item in "$case_name" "slurm-$job.out" "slurm-$job.err"; do
    if [[ -e "$run/$item" ]]; then items+=("$item"); fi
done
temporary="$evidence.tgz"
tar -czf "$temporary" -C "$run" "${items[@]}"
ln "$temporary" "$archive"
rm -- "$temporary"
sha256sum "$archive"
