# S1-Q public qualification in the selected MVP3 workspace — 30 November 2026

**Superseding terminal checkpoint:** job2303214 is COMPLETED/0:0 and all 32
controls are accepted by local archive/vector audit. The researcher requested
[a pause](checkpoints/20261130_pause_s1q_2303214_accepted.md). Do not repeat the
prepare/submit/release commands below; they are historical for a consumed claim.

**Current phase:** job 2303214 already exists. Use
[the one-release/status/collection commands](mvp3_s1q_2303214_release_commands_20261130.md).
Sections 1–4 below preserve the earlier preparation/submission record; do not
repeat them for this consumed claim or submit a replacement.

This supersedes the previous NPAD **path recipe**, preserving its source bundle
and all historical receipts. The researcher requests complete human commands
for one public qualification. Metadata supplied from service0 confirms Python
3.13.15, gurobipy 14.0.0 and all six required packages. This accepts installed
metadata only; native compute/license and current scheduler admission remain
to be observed. No further environment installation or clone is requested.

All new remote uploads, staging, receipts, logs, temporary files and caches go
below `/home/vrrcelestino/model-agrologistic-mvp30`. The existing interpreter and
license are referenced in their existing paths, without copying their contents.
No new file is created directly in `/home/vrrcelestino`. The existing MVP3 base
directory must already exist. Transfer is manual through the operator's existing
MobaXterm SFTP session, which already has the required port/key configuration.

## Frozen package and limits

- New local ZIP: `tmp/s1q-npad-public-20261130-v2.zip`.
- ZIP SHA-256: `25d8aba901a53bb9cb01f6d3e91f80427b0f763e1d3b466ea430b041d546c1f0`.
- Expected remote plan SHA-256:
  `bc6a59dfa13c6a8218cd2844258e1ab52ffb3bfe01b6db61ca99d3978bec068e`.
- Target stage: `.mvp3-s1q-public-source-20261130-v2` below the selected base.
- NEW target claim: `.mvp3-s1q-public-20261130-v2` below the selected base.
- 16 native models and 16 validator guards, one sequential worker, 60 seconds
  native budget per model and 2,700 seconds parent wall time. Allocation request:
  4 CPUs, 4 GiB, 46 minutes including cleanup margin. Method=-1, Threads=0 and
  remaining algorithmic defaults are unchanged.
- No private agricultural data, h215 entry, arrays, automatic retry or merge.
- Runtime Python bytes and Linux plan remain the same as the earlier NPAD
  source preview. The new ZIP additionally binds the revised job paths and
  phase controller. The unchanged plan digest does **not** make the ZIPs interchangeable.

The existing Windows claim stays consumed and unchanged. Its separate audit
accepted 16 native observations and 16 guards after the tuple/list collection
repair. This new NPAD claim is not a retry of the Windows claim.

## 1. Manual MobaXterm transfer

The researcher reports that SCP from PowerShell does not match the required
port/key configuration. The previously prepared `.ps1` helper is superseded
for this workflow and remains historical. It is not the qualification package.
Only that helper was visible in the supplied remote `ls`; the ZIP was absent.
The reported SHA check therefore failed before extraction/preparation.

In the existing MobaXterm SFTP session, upload **this ZIP itself**, without
extracting it locally:

```text
C:\Users\cvict\.codex\worktrees\agro-mvp3-s1-native\agro-gurobi-20261112\tmp\s1q-npad-public-20261130-v2.zip
```

Exact remote destination:

```text
/home/vrrcelestino/model-agrologistic-mvp30/s1q-npad-public-20261130-v2.zip
```

The verified local ZIP is **238486 bytes**, SHA-256 as pinned above. Wait for
the transfer to complete. Do not upload the `.ps1` instead, use the hidden
`.s1q-upload-...` path, or create files directly in the user's home directory.
The already uploaded `.ps1` need not be executed or deleted.

## 2. Unpack and prepare in the existing NPAD session

Run this complete block in the existing NPAD login session. It creates only
the new staging and claim directories below the selected MVP3 base. If any
check fails, stop at that phase and return the output; do not remove artifacts.

```bash
(
set -euo pipefail
umask 077
agroBase=/home/vrrcelestino/model-agrologistic-mvp30
agroPython=/home/vrrcelestino/venv313_g14/bin/python
agroZip="$agroBase/s1q-npad-public-20261130-v2.zip"
agroStage="$agroBase/.mvp3-s1q-public-source-20261130-v2"
test -d "$agroBase" && test ! -L "$agroBase"
test -x "$agroPython"
if ! test -f "$agroZip"; then
    printf 'STOP: upload the ZIP manually in MobaXterm to %s\n' "$agroZip" >&2
    exit 1
fi
ls -l -- "$agroZip"
printf '%s  %s\n' 25d8aba901a53bb9cb01f6d3e91f80427b0f763e1d3b466ea430b041d546c1f0 "$agroZip" | sha256sum --strict -c -
if test -e "$agroStage" || test -L "$agroStage"; then
    printf 'STOP: staging already exists; preserve and inspect %s\n' "$agroStage" >&2
    exit 1
fi
mkdir -- "$agroStage"
"$agroPython" -I -B -m zipfile -e "$agroZip" "$agroStage"
"$agroPython" -I -B - "$agroStage" <<'PY'
import hashlib, json, pathlib, sys
root = pathlib.Path(sys.argv[1]).resolve()
manifest = json.loads((root/'bundle-manifest.json').read_bytes())
assert manifest['target_workspace'] == '/home/vrrcelestino/model-agrologistic-mvp30'
assert manifest['target_stage'] == str(root)
for name, expected in manifest['files'].items():
    path = root/name
    assert path.resolve().is_relative_to(root) and not path.is_symlink()
    assert hashlib.sha256(path.read_bytes()).hexdigest() == expected, name
assert hashlib.sha256((root/'expected-plan.json').read_bytes()).hexdigest() == manifest['expected_remote_plan_sha256']
print('BUNDLE_FILES_VERIFIED')
PY
bash -n "$agroStage/scripts/npad_s1q_operator.sh"
bash -n "$agroStage/scripts/npad_s1q_public_job.sh"
bash "$agroStage/scripts/npad_s1q_operator.sh" prepare
)
```

Success ends with `PREPARED_ONLY; NO_LICENSE_SESSION_OR_JOB`. License selection
checks only existing file/read permissions; contents are never read or hashed.
The parent/user/machine `GRB_LICENSE_FILE` is not changed.

The compute step repeats `--hint=nomultithread` and requests binding diagnostics
without overriding that hint with a binding mode; the Python admission still
checks the actual affinity. SchedMD documents the hint/binding interactions in
the [official srun reference](https://slurm.schedmd.com/srun.html).

## 3. Personal submitting user and default association

The researcher now requires submission only through the personal vrrcelestino
session, without explicit --account. The existing Slurm Account field may
still resolve to sxdsouza automatically; that is resource accounting, not
submission as another user. No account named vrrcelestino is inferred.

The previous test-only request succeeded and displayed prediction 2303201,
but no actual job was submitted by that command. The header-only sacct response
is consistent with this. Never release that predicted identifier. See the
[recorded correction](checkpoints/20261130_s1q_personal_user_default_association.md)
and [official sbatch reference](https://slurm.schedmd.com/sbatch.html).

## 4. One held submission without an explicit account

This complete human-only block supersedes the frozen controller
submit phase, which still contains the old explicit billing option. Copy the
block into the existing NPAD session; no new transfer or package modification
is needed. It retests scheduling with the default association, then submits
one held job if the test passes. Existing receipts prevent repetition. The
old admission.json is preserved; the new disposition is saved separately.

```bash
#!/bin/bash
# Human-only submission under the current user and default Slurm association.
# Preserve the prepared package/claim; submit one held job and never release it here.
(
set -euo pipefail
umask 077
BASE=/home/vrrcelestino/model-agrologistic-mvp30
CLAIM="$BASE/.mvp3-s1q-public-20261130-v2"
STAGE="$BASE/.mvp3-s1q-public-source-20261130-v2"
PY=/home/vrrcelestino/venv313_g14/bin/python
PLAN=bc6a59dfa13c6a8218cd2844258e1ab52ffb3bfe01b6db61ca99d3978bec068e
JOB="$STAGE/scripts/npad_s1q_public_job.sh"
test "$(id -un)" = vrrcelestino
test -d "$BASE" && test ! -L "$BASE"
cd -- "$BASE"
for receipt in submission-intent.json submission.stdout submission.stderr job-id.txt started.json; do
    test ! -e "$CLAIM/$receipt" && test ! -L "$CLAIM/$receipt"
done
"$PY" -X utf8 -B -I "$CLAIM/source/scripts/qualify_s1q_native.py" check \
    --claim "$CLAIM" --plan-sha256 "$PLAN"

# Verify the actual job against the unchanged, hash-pinned uploaded source ZIP.
"$PY" -I -B - "$BASE" "$JOB" <<'PY'
import hashlib, json, pathlib, sys, zipfile
base, job = map(pathlib.Path, sys.argv[1:])
archive = base/'s1q-npad-public-20261130-v2.zip'
assert hashlib.sha256(archive.read_bytes()).hexdigest() == (
    '25d8aba901a53bb9cb01f6d3e91f80427b0f763e1d3b466ea430b041d546c1f0')
with zipfile.ZipFile(archive) as source:
    assert job.read_bytes() == source.read('scripts/npad_s1q_public_job.sh')
print('ORIGINAL_PUBLIC_JOB_VERIFIED')
PY

# Non-submitting retest under the user's default association. No user override.
env -u SBATCH_ACCOUNT -u SBATCH_REQUEUE -u SBATCH_ARRAY_INX \
    sbatch --test-only --no-requeue --partition=intel-256 --qos=preempt \
    "$JOB" "$CLAIM" "$PLAN"

"$PY" -I -B - "$CLAIM" "$PLAN" <<'PY'
import json, pathlib, sys
claim, plan = pathlib.Path(sys.argv[1]), sys.argv[2]
record = {'plan_sha256': plan, 'submitting_user': 'vrrcelestino',
          'explicit_account_option': False, 'association': 'scheduler_default',
          'partition': 'intel-256', 'qos': 'preempt', 'automatic_retry': False}
with (claim/'admission-user-default.json').open('x') as stream:
    json.dump(record, stream)
with (claim/'submission-intent.json').open('x') as stream:
    json.dump({**record, 'new_jobs': 1}, stream)
PY

(set -o noclobber
 env -u SBATCH_ACCOUNT -u SBATCH_REQUEUE -u SBATCH_ARRAY_INX \
    sbatch --parsable --hold --no-requeue --partition=intel-256 --qos=preempt \
    "$JOB" "$CLAIM" "$PLAN" \
    > "$CLAIM/submission.stdout" 2> "$CLAIM/submission.stderr")
JOB_ID=$(cut -d';' -f1 "$CLAIM/submission.stdout")
[[ "$JOB_ID" =~ ^[0-9]+$ ]]
(set -o noclobber; printf '%s\n' "$JOB_ID" > "$CLAIM/job-id.txt")
scontrol show job "$JOB_ID"
printf 'HELD_PUBLIC_JOB=%s; EXPECT_USER=vrrcelestino; CHECK_REQUEUE_ZERO; NO_RELEASE_YET\n' "$JOB_ID"
)
```

Return the actual HELD_PUBLIC_JOB identifier and scontrol output. Require
UserId=vrrcelestino, Requeue=0, four CPUs, 4 GiB, 46 minutes, correct paths and
expected QOS/partition before release. Account may be the default association.
Do not rerun the block after a failed or ambiguous submission.

## 5. Current release gate for held job 2303214

The researcher now requests a single human release, status and collection.
Use the [complete current commands](mvp3_s1q_2303214_release_commands_20261130.md).
They verify the unchanged package, source, job and resources, then delegate
one release to the frozen exclusive-intent phase. No resource change or new
submission is needed. Actual release/results remain pending human receipts.

The [received diagnosis](mvp3_s1q_2303214_readonly_analysis_20261130.md) explains
the raw pending node-count presentation using matching upstream Slurm source.
The earlier resource-update/release helper remains withdrawn and disabled;
do not execute old copies. The new commands do not use that helper.
The prepared batch directives already match the single-process multithreading
pattern. Only the new operator helper is uploaded; frozen source/ZIP/claim
bytes remain unchanged. No replacement job or cancellation.

## 6. Inspect status; collect only after terminal completion

```bash
bash /home/vrrcelestino/model-agrologistic-mvp30/s1q-release-monitor-2303214-20261130.sh status
```

Once root and steps are terminal, the new helper verifies receipts (when
present) and also archives a missing-terminal failure without a restart:

```bash
bash /home/vrrcelestino/model-agrologistic-mvp30/s1q-release-monitor-2303214-20261130.sh collect
```

Return the preparation/admission outputs, job ID, terminal sacct rows and
collection JSON. `COMPLETED/0:0` alone is not acceptance of 32 controls.
Failures, timeouts, missing terminals or ambiguous submissions/releases require
inspection of the preserved attempt, never automatic repetition.

PR167 remains the unchanged Draft foundation. All original inputs, original
public v1–v4 evidence and the consumed Windows S1-Q claim remain preserved.
No agent transfer, NPAD job action, native optimization or merge was performed
while preparing these commands.
