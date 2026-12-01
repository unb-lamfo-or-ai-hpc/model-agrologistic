# S1-Q manual MobaXterm upload correction — 30 November 2026

The researcher requires manual MobaXterm transfer because the existing NPAD
connection needs an explicitly configured port and public key. Use that
existing SFTP session. No PowerShell SCP or new SSH connection is proposed.

The pasted remote `ls` contains `s1q-transfer-20261130-v2.ps1` but no ZIP.
The reported SHA check looked in the superseded hidden upload directory and
failed before extraction/preparation. No new native or scheduler receipt was
provided; do not invent a consumed NPAD claim or resubmit an existing job.

The actual required local file is
`tmp/s1q-npad-public-20261130-v2.zip` (238486 bytes). It was rechecked locally:
SHA-256 `25d8aba901a53bb9cb01f6d3e91f80427b0f763e1d3b466ea430b041d546c1f0`.
Upload it, unextracted, directly to
`/home/vrrcelestino/model-agrologistic-mvp30/s1q-npad-public-20261130-v2.zip`.
Do not create new artifacts directly in `/home/vrrcelestino`.

The [current complete commands](../mvp3_s1q_npad_mvp30_commands_20261130.md)
now check file presence, show its size and verify its hash before creating
staging. Existing staging/claims remain protected against overwrite. Missing
uploads produce a direct diagnostic. The ZIP, worker, plan and phase controller
are unchanged; no new package/version or numerical rerun is needed.

The original `.ps1` helper remains preserved as superseded evidence and need
not be executed or removed. Subsequent admission, held single submission,
manual release and collection phases remain unchanged. The separate gate to
inspect current account/partition/QOS before scheduler admission remains.

No agent remote connection/transfer, optimization, HPC action, h215, remote PR
mutation or merge occurred. PR167, original files, public v1–v4 and the consumed
Windows S1-Q claim remain preserved.
