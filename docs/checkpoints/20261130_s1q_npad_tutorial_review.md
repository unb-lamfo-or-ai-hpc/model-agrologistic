# S1-Q tutorial review; earlier update/release proposal withdrawn — 30 November 2026

The operator asks for the official NPAD tutorial to be reviewed before any
resource update, supplying both the multiple-node and multithreading examples.
Read [the documented review](../mvp3_s1q_npad_tutorial_review_20261130.md).
The page was retrieved and read, not merely inferred from the pasted examples.

The prepared script already uses the NPAD batch-directive syntax: nodes=1,
ntasks=1, cpus-per-task=4. The shared-memory pattern applies; two-node/two-task
or 32-CPU illustrative settings do not replace the public qualification budget.
NumNodes=1-1 is scontrol's documented one-node minimum/maximum notation, not
a batch directive and not a request for two nodes.

The earlier proposal to reapply unchanged node bounds does not establish the
cause of the pending squeue mismatch. Withdraw the update/conditional-release
recipe. Its helper is disabled locally, preserving its prior text. Do not
execute previously copied copies. The latest reported job 2303214 snapshot
remains held; no actual update or release has been reported. No new job is
authorized by this review.

Keep the confirmed discrepancy unresolved, with all original reports intact.
Next diagnostics, if needed, are read-only client version/raw-field inspection
or site clarification. Preserve package/plan/worker bytes, PR167, source inputs,
public v1–v4 and all consumed claims. No native run, HPC job action or merge.
