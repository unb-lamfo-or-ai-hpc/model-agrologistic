# S1-Q 2303214: reconcile one-node bounds and release conditionally

**WITHDRAWN BEFORE EXECUTION — 30 November 2026.** Do not run the historical
block below. Reasserting unchanged bounds was not a demonstrated diagnosis of
the node-count discrepancy. The [NPAD tutorial review](mvp3_s1q_npad_tutorial_review_20261130.md)
supersedes this proposal. Preserve the held job; no update or release is directed.

## Historical proposal retained for traceability

Run the block below once in the existing NPAD session. It operates only on
existing held job 2303214, preserves before/after receipts and reasserts the
already intended one-node minimum/maximum. It performs no submission.

Release is executed only if both readbacks then agree on one node and all
ownership/hold/resource guards pass. Otherwise it stops with the job held.
No root cause or success of the update is assumed. The original package,
worker and plan remain unchanged. No new upload is needed.

Official operation reference: [scontrol NumNodes](https://slurm.schedmd.com/scontrol.html).

Copy only the shell commands, excluding Markdown fence lines.

```bash
#!/bin/bash
# Human-only reconciliation of the SAME held job; no submission or model change.
(
set -euo pipefail
umask 077
BASE=/home/vrrcelestino/model-agrologistic-mvp30
CLAIM="$BASE/.mvp3-s1q-public-20261130-v2"
OP="$BASE/.mvp3-s1q-public-source-20261130-v2/scripts/npad_s1q_operator.sh"
test "$(id -un)" = vrrcelestino
test "$(cat "$CLAIM/job-id.txt")" = 2303214
test ! -e "$CLAIM/started.json"
test ! -e "$CLAIM/release-intent.txt"

check_held() {
    [[ " $1 " == *" JobId=2303214 "* ]] || return 1
    [[ " $1 " == *" UserId=vrrcelestino("* ]] || return 1
    [[ " $1 " == *" JobState=PENDING "* ]] || return 1
    [[ " $1 " == *" Reason=JobHeldUser "* ]] || return 1
    [[ " $1 " == *" Requeue=0 "* && " $1 " == *" Restarts=0 "* ]] || return 1
    [[ " $1 " == *" NumCPUs=4 "* && " $1 " == *" NumTasks=1 "* ]] || return 1
    [[ " $1 " == *" CPUs/Task=4 "* && " $1 " == *" MinMemoryNode=4G "* ]] || return 1
    [[ " $1 " == *" TimeLimit=00:46:00 "* && " $1 " == *" Partition=intel-256 "* ]] || return 1
    [[ " $1 " == *" WorkDir=$BASE "* ]] || return 1
    [[ " $1 " == *" NumNodes=1-1 "* || " $1 " == *" NumNodes=1 "* ]] || return 1
}

before=$(command scontrol -o show job 2303214)
check_held "$before"
(set -o noclobber; printf '%s\n' "$before" > "$CLAIM/nodes-review-before.txt")
(set -o noclobber; command squeue -j 2303214 -h -o '%i|%u|%T|%D|%C|%R' \
    > "$CLAIM/nodes-review-queue-before.txt")
# Reassert the existing one-node minimum AND maximum while retaining the hold.
command scontrol update JobId=2303214 NumNodes=1-1
after=$(command scontrol -o show job 2303214)
queue=$(command squeue -j 2303214 -h -o '%i|%u|%T|%D|%C|%R')
(set -o noclobber; printf '%s\n' "$after" > "$CLAIM/nodes-review-after.txt")
(set -o noclobber; printf '%s\n' "$queue" > "$CLAIM/nodes-review-queue-after.txt")
printf '%s\n%s\n' "$after" "$queue"
check_held "$after"
if [[ "$queue" != '2303214|vrrcelestino|PENDING|1|4|(JobHeldUser)' ]]; then
    printf 'STOP_HELD: node counts remain inconsistent; preserve receipts, do not repeat.\n' >&2
    exit 1
fi
# The frozen release phase has its own exclusive intent and recorded response.
bash "$OP" release
command squeue -j 2303214 -h -o '%i|%u|%T|%D|%C|%R'
)
```

Return the printed readbacks, release status if present and existing-job status.
If it stops or a receipt already exists, do not repeat the block, delete a
receipt, release manually or submit a new job; inspect the preserved attempt.
