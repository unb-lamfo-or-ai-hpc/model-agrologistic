# S1-Q 2303214 read-only diagnostic received — 30 November 2026

Read [the analysis](../mvp3_s1q_2303214_readonly_analysis_20261130.md) and
`../evidence/mvp3_s1q_2303214_readonly_analysis_20261130.json`.

The human diagnostic captured 20:37:17–18 UTC. Twelve probes succeeded; only
scontrol --json failed because that option is unavailable in the reported
Slurm 22.05.11 client. The successful queue JSON retains node_count=2/max_nodes=1.
The held-job before/after records are identical. No allocation or execution is
evidenced. Submitted/staged batch bytes agree with the local original hash.

Matching upstream source explains raw two versus displayed 1-1: squeue prints
the raw count and scontrol caps the pending minimum at the maximum. An upstream
controller fallback can also reproduce the raw two/max one by its rounding
order. That producing branch remains an inference: deployed controller version,
patches and internal state are not audited. No resource change is justified.

The raw pasted attachment is retained unchanged; extracted JSON is derivative.
A short PT-BR prompt for cfl-gurobi-gnn is prepared locally, not transmitted.
PR167, originals, v1–v4, public ZIP, frozen batch, plan and claims are preserved.
The earlier update/release proposal remains withdrawn and disabled. Native
NPAD qualification still needs execution receipts. No agent NPAD connection,
job update/release/submission, optimization, h215, commit/push or merge occurs.

Local recording checks passed: 13 probe statuses; matching snapshot/batch/ZIP
identity; eight original files and five historical receipt/archive hashes
matching their frozen baseline; five illustrative upstream arithmetic cases.
These checks do not execute Slurm or certify actual compute execution.
