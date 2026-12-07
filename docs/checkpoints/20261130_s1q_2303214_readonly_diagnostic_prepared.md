# S1-Q job 2303214 read-only diagnosis prepared — 30 November 2026

The researcher authorizes autonomous preparation of read-only diagnosis only:
no job update, release or resubmission. All NPAD command execution remains
human-only. The previous resource-reassertion/release helper stays withdrawn.

Read [the complete ready-to-copy commands](../mvp3_s1q_2303214_readonly_diagnostic_20261130.md).
The local helper is `tmp/s1q-readonly-2303214.sh`. It requires personal user
vrrcelestino, the existing MVP3 base and job-id.txt=2303214. It writes only a
new private diagnostic directory below that base, outside the prepared claim.

Thirteen bounded probes read client versions, before/after job records,
explicit squeue/local/maximum-node fields, raw JSON from both clients,
accounting request/allocation fields, stored batch text and partition policy.
No srun, sbatch, scancel, resource update, hold/release, requeue or solver is
invoked. scontrol write batch_script 2303214 - retrieves only the existing
script to stdout, per official documentation; no job is modified.

The formatter retains raw node values, filters printed JSON to the target job's
resource fields and does not dump environment/credentials. Unsupported JSON
options or individual probe errors are saved and do not stop other reads.
Each probe is limited to 20 seconds plus a five-second termination margin,
with no automatic retry. Output includes a printed/saved summary.json and
hashed original stdout/stderr/exit-code evidence.

Local checks: Bash syntax passed; embedded Python parsed; the 13 command vectors
were audited for read-only scope. Two synthetic formatter controls passed:
normal raw JSON with target-only filtering and script identity, and unsupported
JSON with changed script bytes. The before/after node mismatch is preserved,
not rounded away or declared resolved. Native imports and forbidden execution
attempts were zero in the synthetic guarded checks. No actual Slurm query was
executed by the agent or tests.

Actual diagnosis is pending the human's output. The last operator state still
shows 2303214 held with conflicting one-node bounds and pending node count two.
No allocation, cause, numerical result or successful native qualification is
inferred. PR167, original inputs, v1–v4, the prepared ZIP/worker/plan and all
consumed claims remain preserved. No h215 or merge.
