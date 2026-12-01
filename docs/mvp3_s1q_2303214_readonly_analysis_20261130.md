# S1-Q 2303214: received read-only diagnosis and NPAD lessons — 30 November 2026

## Evidence and bounded conclusion

The researcher supplied the completed diagnostic collected at
2026-11-30T20:37:17Z–20:37:18Z (17:37:17–18 America/Sao_Paulo), under
`/home/vrrcelestino/model-agrologistic-mvp30/.s1q-readonly-2303214-HdScTxEY`.
The original pasted attachment is retained byte-for-byte as
`evidence/mvp3_s1q_2303214_readonly_operator_original_20261130.txt`.
The extracted JSON is a derivative, not a claim of possessing the remote raw
stdout/stderr files. Their supplied hashes are preserved as human receipts.

Twelve of thirteen probes succeeded. All three clients report Slurm 22.05.11.
The only nonzero probe is unsupported `scontrol --json`; its explicit option
error explains the derivative JSONDecodeError. `squeue --json` works. This is
a client capability difference, not a job, solver or license failure. Future
diagnostics should detect capabilities separately and retain a text fallback.

| Received field | Interpretation |
| --- | --- |
| PENDING / JobHeldUser; runtime zero; Requeue=0; Restarts=0 | Job was still held at this snapshot; there is no native qualification result. |
| Empty NodeList and AllocTRES; unknown start/end | No compute allocation is evidenced. Pending AllocCPUS=4 or ExitCode=0:0 does not establish execution. |
| UserId=vrrcelestino; Account/GroupId=sxdsouza | Personal ownership is correct. The default billing association is distinct from the login; SubmitLine contains no explicit --account. |
| Stored batch SHA-256 equals staged SHA-256 | The received receipt verifies identical submitted/staged bytes; local batch bytes independently match the same hash. |
| Stored nodes=1, ntasks=1, cpus-per-task=4; request TRES node=1 | The submitted source and requested resource envelope still describe one shared-memory worker. |
| Raw queue node_count=2, max_nodes=1, tasks=1, cpus=4 | The pending presentation discrepancy is real in the raw report, not a default output-column mistake. It does not establish two allocated nodes. |

Stored/staged batch SHA-256:
`0ad8548b6fe21ca6a61e632dffd742750cde5afbfadb2c71ca7a84d08c8b375a`.
The before/after scontrol readbacks and their reported stdout hashes agree:
`348612041c2d767f3ad5cc40a96ee3dac56f1271b542d3c1ab24af48cdadc17d`.
This bounds the observed reading interval; it is not a fresh live-state query.

The JSON serializer returns cpus_per_task=null while both the stored script
and textual job/queue fields say four. Preserve that null; do not convert it
to zero or infer a missing CPU request. The JSON server-version metadata is
also null: the three reported versions establish client versions only.

## Version-specific explanation

The primary SchedMD source tag `slurm-22-05-11-1`, matching the reported client
version, explains why the same raw values can produce the two displays:

1. [`src/squeue/print.c`](https://github.com/SchedMD/slurm/blob/slurm-22-05-11-1/src/squeue/print.c),
   `_print_job_num_nodes`, prints num_nodes directly: two.
2. [`src/api/job_info.c`](https://github.com/SchedMD/slurm/blob/slurm-22-05-11-1/src/api/job_info.c),
   `slurm_sprint_job_info`, caps the displayed pending minimum at max_nodes
   when the latter is nonzero and smaller. Raw two/max one therefore prints
   NumNodes=1-1. That range is a display of pending bounds, not a batch command.
3. [`src/slurmctld/job_mgr.c`](https://github.com/SchedMD/slurm/blob/slurm-22-05-11-1/src/slurmctld/job_mgr.c),
   `_pack_default_job_details`, has a fallback for cpus_per_task>1 that first
   applies the minimum-node bound and then adds one for a task-count remainder.
   With one task, minimum one and an illustrative 16 task slots per node,
   the integer quotient is zero, becomes one after MAX, then becomes two
   after the remainder increment. The transmitted maximum remains one.

This is a concrete upstream arithmetic path compatible with the observed
raw two/max one. The 16 slots (64 CPUs divided by four) are illustrative,
not an inspected per-node configuration. Earlier branches can transmit a
cached estimate; the diagnostic does not expose those controller internals.
The installed controller version, binary identity and site patches were not
audited. Thus the display mapping is established in the matching upstream
client source; execution of this particular controller fallback remains an
inference, not a proved local Slurm defect or an allocation certificate.

There is consequently no evidence-based reason to change the one-node
request, add MPI tasks, reassert NumNodes or submit a replacement. The earlier
update/release helper stays disabled and its original stays historical. A
future authorized release, if requested, should retain the same claim/job and
validate actual allocation and native receipts at execution; it should not
require changing scientific defaults to make pending displays agree.

## Lessons for cfl-gurobi-gnn and continuation

The short PT-BR transfer prompt is
[`prompts/cfl_gurobi_gnn_npad_lessons_20261130.txt`](prompts/cfl_gurobi_gnn_npad_lessons_20261130.txt).
It is prepared for the researcher to copy, not sent to another chat. It transfers
version/capability checks, resource semantics, manual MobaXterm handling,
personal-user/default-association checks and preservation of one-use receipts.
It does not transfer Agrologistic job IDs, claims, paths, resource limits,
scientific decisions or execution authorization to the other project.

The portal's multithreading and MPI examples describe different execution
models; choose according to the actual application rather than copying its
CPU counts or historical partition names. Reference:
[official NPAD introduction part 3](https://npad.ufrn.br/tutorials/intermediate/introduction_part_3/).
The observed partition permits oversubscription and PreemptMode=CANCEL;
neither an exclusive allocation nor successful completion can be assumed.

No new remote commands are needed to explain this display mapping. Under the
current read-only mandate no update, release, resubmission, cancellation,
optimization, h215, package change or merge is performed or directed. Public
NPAD native qualification remains pending actual execution receipts. PR167,
original data, historical v1–v4 and all consumed claims are preserved.

The final pasted Markdown fence started a shell continuation that the user
interrupted with Ctrl+C. This is not evidence of cancelling the held Slurm job;
copy only command contents, excluding fence markers, in future terminal steps.

## Local recording checks

The standard-library recorder extracted the supplied JSON, checked all 13
probe statuses and the before/after identity, and matched the frozen local
batch and public ZIP hashes. All eight original supplied files and all five
historical v1–v4 receipt/archive hashes were rechecked against the preparation
baseline and match. Five illustrative arithmetic cases reproduce raw two and
displayed 1-1 without Slurm, native imports or solver calls. These are local
recording/arithmetic checks, not a compute qualification or deployed-code audit.
The CFL prompt contains 213 whitespace-delimited words. PR167 was not changed;
its previously recorded remote state was retained without a fresh remote query.
