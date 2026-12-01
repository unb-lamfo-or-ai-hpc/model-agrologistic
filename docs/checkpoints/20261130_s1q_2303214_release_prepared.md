# S1-Q 2303214 human release prepared — 30 November 2026

The researcher now requests commands for one release of existing job 2303214
and observation/collection. Read
[the complete commands](../mvp3_s1q_2303214_release_commands_20261130.md).
No actual release or native NPAD result is reported yet.

The new helper is outside the frozen package/claim and is uploaded manually
to the chosen MVP3 base. It verifies ZIP/stage/plan/runtime, job ownership,
held state, request resources, paths and submitted script. It delegates only
one release to the original hash-verified phase with exclusive intent before
the scheduler call. The withdrawn resource-update helper remains disabled.
There is no resource update, submit/requeue/cancel, retry or direct execute.

Status is read-only and repeatable. Collection requires terminal accounting,
checks the original public receipts and produces a SHA-bound diagnostic ZIP
for manual return. An interrupted release must never be repeated or have its
intent removed. Preserve every negative/partial outcome and original receipt.

Local syntax and five embedded Python parse checks passed; the received held
snapshot passes; 14 unsafe variants and active/missing accounting are refused.
No agent Slurm/NPAD or optimizer action occurred. The source ZIP, batch, plan,
runtime, license-selection scope, PR167, original data and v1–v4 are unchanged.
No h215, automatic follow-on, commit/push or merge. Qualification awaits the
human's actual scheduler and public result receipts.
