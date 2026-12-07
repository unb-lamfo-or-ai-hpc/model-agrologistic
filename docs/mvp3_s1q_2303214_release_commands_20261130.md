# One human release of S1-Q job 2303214 — 30 November 2026

**Completed and paused:** the returned original evidence was audited; job2303214
and all 32 public controls are accepted. Read
[the pause checkpoint](checkpoints/20261130_pause_s1q_2303214_accepted.md).
The release below is historical and consumed: never repeat it. Resume project
work only on the researcher's explicit return.

The researcher now requests complete commands to release the existing held
job once and observe its public qualification. This supersedes the previous
read-only-only mandate for this specific human release. It does not revive
the withdrawn resource-update helper. No scheduler action has been executed
by the agent and no actual release/result is reported yet.

The existing job, plan, source, batch, 4 CPU / 4 GiB / 46 minute request and
child-only license selection remain unchanged. The one worker executes 16
public models plus 16 non-native guards, with the previously frozen limits.
There is no new submission, resource update, h215 or merge. PR167, original
inputs, historical v1–v4 and every claim remain preserved.

## 1. Manual MobaXterm upload

Upload this new **operator helper only**, without replacing the ZIP, source,
batch or prepared claim:

```text
C:\Users\cvict\.codex\worktrees\agro-mvp3-s1-native\agro-gurobi-20261112\tmp\s1q-release-monitor-2303214-20261130.sh
```

Exact destination in the existing configured MobaXterm session:

```text
/home/vrrcelestino/model-agrologistic-mvp30/s1q-release-monitor-2303214-20261130.sh
```

SHA-256:
`dc3768205987fd10e420d53bd06ebd31da51720c8f809837f827f095bc9ee200`.
All new evidence directories are also created below that MVP3 base. Nothing
is uploaded or created directly in `/home/vrrcelestino`.

## 2. Verify and release once

Copy only the Bash commands below, excluding Markdown fence markers. Execute
this block once in the existing personal vrrcelestino login session:

```bash
(
set -euo pipefail
agroBase=/home/vrrcelestino/model-agrologistic-mvp30
agroHelper="$agroBase/s1q-release-monitor-2303214-20261130.sh"
test "$(id -un)" = vrrcelestino
printf '%s  %s\n' dc3768205987fd10e420d53bd06ebd31da51720c8f809837f827f095bc9ee200 "$agroHelper" | sha256sum --strict -c -
bash -n "$agroHelper"
bash "$agroHelper" release
)
```

The helper first verifies the original uploaded ZIP, staged manifest/helpers,
expected plan and every frozen runtime file. It checks job-id.txt=2303214,
absence of release/execution receipts, then runs only the frozen worker's
no-solver check. Fresh textual Slurm readback must match personal ownership,
PENDING/JobHeldUser, zero restarts/requeue, the approved resources, command,
plan and paths. Stored batch bytes must match the original SHA-256. It accepts
the explained pending range representation 1-1 and does not demand that
squeue's pending estimate change before release.

Only after all gates pass does it invoke the original hash-verified operator
release phase once. That phase exclusively creates `release-intent.txt` before
its single `scontrol release` call and preserves stdout/stderr. It cannot be
repeated by another invocation using the same exclusive receipt. The new
helper has no submit action and no update/requeue/cancel action.

Success prints `RELEASE_REQUEST_RECORDED=2303214` followed by
`RELEASE_PHASE_EXIT=0; DO_NOT_REPEAT_RELEASE`. It may remain PENDING for normal
scheduling reasons. Release success does not imply immediate execution.
If the attempt fails or its response is interrupted/ambiguous, keep all
receipts and use only status; never delete the intent or repeat release.

Semantics are documented in the
[matching Slurm 22.05.11 scontrol manual](https://github.com/SchedMD/slurm/blob/slurm-22-05-11-1/doc/man/man1/scontrol.1).
Modern JSON options are not assumed by this helper.

## 3. Observe, without releasing again

This read-only observation can be repeated manually, for example after
30–60 seconds. It records each observation in a fresh evidence directory:

```bash
bash /home/vrrcelestino/model-agrologistic-mvp30/s1q-release-monitor-2303214-20261130.sh status
```

It prints queue state, accounting for the root and steps, requested/allocated
TRES, CPUs/nodes/memory, start/end, exit codes and the presence of the public
receipts. Every scheduler read is bounded by 20 seconds plus a five-second
termination margin. There is no automatic retry, scheduler polling loop,
environment dump, license read, native import or optimizer call in status.

Pending raw node_count=2 remains a version-specific estimate, not an allocation
certificate. An empty queue alone is not completion: inspect accounting. While
the job runs, the original 2,700 second parent and 46 minute allocation limits
remain in effect. If preempted/timed out/rejected, preserve that outcome; do
not release, execute, requeue or submit the claim again.

## 4. Collect after accounting is terminal

Once the root and listed steps are terminal, run:

```bash
bash /home/vrrcelestino/model-agrologistic-mvp30/s1q-release-monitor-2303214-20261130.sh collect
```

If accounting is still active or unavailable, collection stops before reading
the native result; repeat only status until accounting closes. Collection is
a repeatable observation, not a second execution. It invokes the frozen
collector only when a terminal receipt exists, with its no-solver barrier.
No algorithmic parameters, source bytes or original receipts are modified.

The final collection summary reports collector status, 16 native models,
16 non-native guards and 32 records. Acceptance also requires the expected
root/batch/extern/step-0 accounting records all COMPLETED/0:0. This combines
scheduler closure with the independently checked control receipts; neither
alone is sufficient. Missing terminal receipts still produce a diagnostic
archive after scheduler closure, without claiming qualification.

Return the printed summary, `EVIDENCE_DIR`, `EVIDENCE_ZIP` and `EVIDENCE_SHA256`.
Download the indicated ZIP and adjacent `.zip.sha256` manually with MobaXterm
and attach them for analysis. Their directory is a fresh
`.s1q-collect-2303214-XXXXXXXX` below the approved MVP3 base.

The ZIP preserves public claim receipts, the exact frozen source, Slurm logs
and collection observations with a member SHA-256 inventory. It excludes
tmp/cache directories, external agricultural inputs, the installed engine
binary and license contents. Raw engine startup/exception text remains
suppressed by the original worker. No production or h215 admission follows
from successful tiny public qualification.

## Local verification and limitations

Bash syntax passed without executing the helper. All five embedded Python
blocks parsed; the received held snapshot passes the resource/identity parser.
Fourteen unsafe snapshot variants were refused. Four synthetic accounting
cases cover completed records, missing root, active step and unknown end.
These are local parser/refusal checks only, not a scheduler run or native
qualification. The preparation evidence is
`evidence/mvp3_s1q_2303214_release_preparation_20261130.json`.
