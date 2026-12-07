# Read-only diagnosis of S1-Q job 2303214 — 30 November 2026

Copy the complete Bash block below into the existing NPAD session. No new
upload, package edit, job submission, resource update or release is required.
It creates a fresh private evidence directory strictly below
/home/vrrcelestino/model-agrologistic-mvp30, outside the prepared claim.

The 13 finite probes capture client paths/versions, detailed job text, explicit
queue fields/local view/max-node fields, both clients JSON, accounting request
and allocation fields, original stored batch text and the selected partition.
A final job snapshot bounds the reading interval. Each client query has a
20-second timeout plus up to five seconds for termination; no automatic retry.

Unsupported options or JSON plugins are preserved as nonzero statuses and
parser diagnostics, never interpreted as job failure or permission to install
anything. The formatter prints only this job resource fields, records raw
values without inferring a cause, and compares the stored/submitted script
against the staged original. It does not execute either script. No solver or
license module is imported. The complete environment and license are not read.

The command named scontrol write batch_script with a final dash retrieves the
existing script to stdout; it does not modify the job or run it. Official
references: [scontrol](https://slurm.schedmd.com/scontrol.html),
[squeue](https://slurm.schedmd.com/squeue.html),
[sacct](https://slurm.schedmd.com/sacct.html).

Copy only the commands, excluding Markdown fence markers.

```bash
#!/bin/bash
# Human-only read-only Slurm diagnosis; writes only NEW local evidence files.
(
set -euo pipefail
umask 077
BASE=/home/vrrcelestino/model-agrologistic-mvp30
CLAIM="$BASE/.mvp3-s1q-public-20261130-v2"
STAGE="$BASE/.mvp3-s1q-public-source-20261130-v2"
PY=/home/vrrcelestino/venv313_g14/bin/python
test "$(id -un)" = vrrcelestino
test -d "$BASE" && test ! -L "$BASE"
test "$(cat "$CLAIM/job-id.txt")" = 2303214
test -x "$PY"
command -v timeout >/dev/null
DIAG=$(mktemp -d "$BASE/.s1q-readonly-2303214-XXXXXXXX")
date -u '+%Y-%m-%dT%H:%M:%SZ' > "$DIAG/started-utc.txt"
printf 'DIAGNOSTIC_DIR=%s\n' "$DIAG"

probe() {
    local label=$1 code
    shift
    if command timeout --kill-after=5s 20s "$@" \
        > "$DIAG/$label.stdout" 2> "$DIAG/$label.stderr"; then
        code=0
    else
        code=$?
    fi
    printf '%s\n' "$code" > "$DIAG/$label.exit-code"
    printf '%s exit=%s\n' "$label" "$code"
}

# Metadata only; never dump the complete environment or credentials.
for tool in scontrol squeue sacct; do
    type -P "$tool" || true
done > "$DIAG/client-paths.txt"
probe 01-scontrol-version scontrol --version
probe 02-squeue-version squeue --version
probe 03-sacct-version sacct --version
probe 04-job-before scontrol -d -o show job 2303214
probe 05-queue-fields squeue -h -j 2303214 -o '%i|%u|%T|%D|%C|%R'
probe 06-queue-local squeue --local -h -j 2303214 -o '%i|%u|%T|%D|%C|%R'
probe 07-queue-limits squeue -h -j 2303214 -O 'JobID:12,UserName:18,State:16,NumNodes:10,MaxNodes:10,NumCPUs:10,NumTasks:10,cpus-per-task:14,Reason:24'
probe 08-job-json scontrol --json show job 2303214
probe 09-queue-json squeue --json -j 2303214
probe 10-accounting sacct -X -n -P -j 2303214 --format=JobIDRaw,User%32,Account%32,Partition%32,QOS,State,ReqNodes,NNodes,ReqCPUS,AllocCPUS,ReqMem,ReqTRES,AllocTRES,NodeList,Submit,Start,End,SubmitLine%1000
# This retrieves the stored batch text to stdout; it does not modify or execute it.
probe 11-submitted-script scontrol write batch_script 2303214 -
probe 12-partition scontrol -o show partition intel-256
probe 13-job-after scontrol -d -o show job 2303214
date -u '+%Y-%m-%dT%H:%M:%SZ' > "$DIAG/finished-utc.txt"

"$PY" -I -B - "$DIAG" "$STAGE/scripts/npad_s1q_public_job.sh" <<'PY'
import hashlib, json, pathlib, sys
root, staged = map(pathlib.Path, sys.argv[1:])
def read(name):
    return (root/name).read_text(errors='replace').strip()
summary = {
    'scope': 'read_only_job_2303214; no scheduler mutation or solver invocation',
    'diagnostic_directory': str(root),
    'started_utc': read('started-utc.txt'), 'finished_utc': read('finished-utc.txt'),
    'client_paths': read('client-paths.txt').splitlines(),
    'probe_exit_codes': {p.name.removesuffix('.exit-code'): int(p.read_text())
                         for p in sorted(root.glob('*.exit-code'))},
    'versions': {n: read(n+'.stdout') for n in (
        '01-scontrol-version','02-squeue-version','03-sacct-version')},
    'text_readbacks': {n: read(n+'.stdout') for n in (
        '04-job-before','05-queue-fields','06-queue-local','07-queue-limits',
        '10-accounting','12-partition','13-job-after')},
    'raw_resource_fields': {},
}
for name in ('08-job-json','09-queue-json'):
    try:
        data = json.loads(read(name+'.stdout'))
        rows = data.get('jobs', [])
        def is_target(row):
            job_id = row.get('job_id')
            if isinstance(job_id, dict):
                job_id = job_id.get('number')
            return str(job_id) == '2303214'
        rows = [row for row in rows if is_target(row)]
        summary['raw_resource_fields'][name] = {
            'server_slurm_metadata': data.get('meta', {}).get('slurm'),
            'matching_job_records': len(rows),
            'jobs': [{k: v for k, v in row.items() if any(word in k.lower()
                     for word in ('node','cpu','task','tres','job_id','state','resource'))}
                     for row in rows],
        }
    except (ValueError, TypeError, AttributeError) as exc:
        summary['raw_resource_fields'][name] = {'parse_error_class': type(exc).__name__,
            'note': 'Preserved stdout/stderr; no plugin installation or retry.'}
summary['failed_probe_stderr'] = {
    label: read(label+'.stderr')[:2000]
    for label, code in summary['probe_exit_codes'].items() if code != 0
}
raw = (root/'11-submitted-script.stdout').read_bytes()
if read('11-submitted-script.exit-code') == '0' and raw.startswith(b'#!'):
    expected = staged.read_bytes()
    summary['submitted_script'] = {
        'sha256': hashlib.sha256(raw).hexdigest(),
        'staged_sha256': hashlib.sha256(expected).hexdigest(),
        'byte_identical': raw == expected,
        'newline_normalized_equal': raw.replace(b'\r\n', b'\n') == expected.replace(b'\r\n', b'\n'),
        'batch_directives': [line for line in raw.decode(errors='replace').splitlines()
                             if line.lstrip().startswith('#SBATCH')],
    }
summary['evidence_sha256'] = {p.name: hashlib.sha256(p.read_bytes()).hexdigest()
                             for p in sorted(root.iterdir()) if p.is_file()}
with (root/'summary.json').open('x') as stream:
    json.dump(summary, stream, indent=2)
print(json.dumps(summary, indent=2))
PY
printf 'READ_ONLY_DIAG_COMPLETE=%s\n' "$DIAG/summary.json"
)
```

Return the printed JSON summary and READ_ONLY_DIAG_COMPLETE path. The same
summary is saved as summary.json in the newly created directory; all command
stdout/stderr/exit codes are retained there. Do not paste full environment,
license files or unrelated job data.

No action follows automatically from any result. Job 2303214 remains under
the same hold unless another actor changes it. The earlier resource-update/
conditional-release proposal stays withdrawn. PR167, original inputs, public
v1-v4 and all existing claims remain untouched. No agent cluster access or
real diagnosis execution is claimed during preparation.
