#!/bin/bash
# Human-only phases. Every created path is below the selected MVP3 workspace.
set -euo pipefail
umask 077
BASE=/home/vrrcelestino/model-agrologistic-mvp30
STAGE="$BASE/.mvp3-s1q-public-source-20261130-v2"
CLAIM="$BASE/.mvp3-s1q-public-20261130-v2"
PY=/home/vrrcelestino/venv313_g14/bin/python
LICENSE=/home/vrrcelestino/model-agrologistic/secrets/gurobi.lic
ACTION=${1:?Use prepare, admit, submit, release, status or collect}
test -d "$BASE" && test ! -L "$BASE"
test -d "$STAGE" && test ! -L "$STAGE"
test -x "$PY"
cd -- "$BASE"
PLAN=$("$PY" -I -B - "$STAGE/bundle-manifest.json" <<'PY'
import json, pathlib, sys
print(json.loads(pathlib.Path(sys.argv[1]).read_bytes())['expected_remote_plan_sha256'])
PY
)
[[ "$PLAN" =~ ^[0-9a-f]{64}$ ]]
WORKER="$CLAIM/source/scripts/qualify_s1q_native.py"
JOB="$STAGE/scripts/npad_s1q_public_job.sh"

check_plan() {
    printf '%s  %s\n' "$PLAN" "$CLAIM/plan.json" | sha256sum --strict -c -
    "$PY" -X utf8 -B -I "$WORKER" check --claim "$CLAIM" --plan-sha256 "$PLAN"
}

job_id() {
    JOB_ID=$(cat "$CLAIM/job-id.txt")
    [[ "$JOB_ID" =~ ^[0-9]+$ ]]
}

case "$ACTION" in
prepare)
    test ! -e "$CLAIM" && test ! -L "$CLAIM"
    "$PY" -I -B "$STAGE/scripts/check_s1q_environment.py" \
        --expected-prefix /home/vrrcelestino/venv313_g14 --output "$STAGE/environment.json"
    # Only existence/readability is checked. License bytes are never inspected.
    test -f "$LICENSE" && test -r "$LICENSE"
    "$PY" -X utf8 -B -I "$STAGE/scripts/qualify_s1q_native.py" prepare \
        --output "$CLAIM" --license-file "$LICENSE"
    mkdir -- "$CLAIM/tmp" "$CLAIM/cache"
    check_plan
    bash -n "$JOB"
    printf 'PREPARED_ONLY; NO_LICENSE_SESSION_OR_JOB; PLAN=%s\n' "$PLAN"
    ;;
admit)
    ACCOUNT=${2:?Account from current association required}
    PARTITION=${3:?Currently eligible partition required}
    QOS=${4:?Currently eligible QOS required}
    check_plan
    test ! -e "$CLAIM/submission-intent.json"
    # Persist eligible settings only after the scheduler's non-submitting test succeeds.
    sbatch --test-only --account="$ACCOUNT" --partition="$PARTITION" --qos="$QOS" \
        "$JOB" "$CLAIM" "$PLAN"
    "$PY" -I -B - "$CLAIM/admission.json" "$PLAN" "$ACCOUNT" "$PARTITION" "$QOS" <<'PY'
import json, pathlib, sys
with pathlib.Path(sys.argv[1]).open('x') as stream:
    json.dump(dict(zip(('plan_sha256','account','partition','qos'), sys.argv[2:], strict=True)), stream)
PY
    ;;
submit)
    check_plan
    test ! -e "$CLAIM/started.json"
    mapfile -t CONFIG < <("$PY" -I -B - "$CLAIM/admission.json" "$PLAN" <<'PY'
import json, pathlib, sys
record=json.loads(pathlib.Path(sys.argv[1]).read_bytes())
assert record['plan_sha256']==sys.argv[2]
for key in ('account','partition','qos'):
    value=record[key]
    assert isinstance(value,str) and value and '\n' not in value
    print(value)
PY
    )
    test "${#CONFIG[@]}" = 3
    "$PY" -I -B - "$CLAIM/submission-intent.json" "$PLAN" <<'PY'
import json, pathlib, sys
with pathlib.Path(sys.argv[1]).open('x') as stream:
    json.dump({'plan_sha256':sys.argv[2], 'new_jobs':1, 'automatic_retry':False}, stream)
PY
    (set -o noclobber
     sbatch --parsable --hold --account="${CONFIG[0]}" --partition="${CONFIG[1]}" \
        --qos="${CONFIG[2]}" "$JOB" "$CLAIM" "$PLAN" \
        > "$CLAIM/submission.stdout" 2> "$CLAIM/submission.stderr")
    JOB_ID=$(cut -d';' -f1 "$CLAIM/submission.stdout")
    [[ "$JOB_ID" =~ ^[0-9]+$ ]]
    (set -o noclobber; printf '%s\n' "$JOB_ID" > "$CLAIM/job-id.txt")
    scontrol show job "$JOB_ID"
    printf 'HELD_PUBLIC_JOB=%s; INSPECT_BEFORE_ONE_MANUAL_RELEASE\n' "$JOB_ID"
    ;;
release)
    job_id
    test ! -e "$CLAIM/started.json"
    (set -o noclobber; : > "$CLAIM/release-intent.txt")
    (set -o noclobber; scontrol release "$JOB_ID" \
        > "$CLAIM/release.stdout" 2> "$CLAIM/release.stderr")
    printf 'RELEASE_REQUEST_RECORDED=%s; NEVER_REPEAT_AMBIGUOUS_RELEASE\n' "$JOB_ID"
    ;;
status)
    job_id
    sacct -j "$JOB_ID" --parsable2 \
        --format=JobIDRaw,State,ElapsedRaw,ExitCode,AllocCPUS,ReqMem,MaxRSS,NodeList
    ;;
collect)
    test -f "$CLAIM/terminal.json"
    "$PY" -X utf8 -B -I "$WORKER" collect --claim "$CLAIM" --plan-sha256 "$PLAN"
    ;;
*) printf 'UNKNOWN_ACTION; NO_SUBMISSION\n' >&2; exit 2 ;;
esac
