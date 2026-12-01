# S1-Q scheduler association received; admission pending — 30 November 2026

The operator supplied fresh sacctmgr and sinfo outputs, preserved in
[the structured report](../evidence/mvp3_s1q_npad_scheduler_reported_20261130.json).
Account sxdsouza and allowed/default QOS preempt are observed. The CPU partition
intel-256 is up (seven nodes listed) with nominal wall limit 20 days, covering
the requested 46 minutes. This does not prove account/partition eligibility,
QOS limits or current quota; the next phase remains sbatch --test-only.

Use the frozen controller's `admit sxdsouza intel-256 preempt`. Request no
automatic requeue through a command-scoped SBATCH_NO_REQUEUE=1, removing any
inherited SBATCH_REQUEUE. Apply the same scope to the later single held submit
and inspect Requeue=0 before release. This requests the documented Slurm
no-requeue policy without modifying the uploaded bundle, prepared claim,
worker, solver settings or global shell environment. The one-use claim and
exclusive submission/release intents remain in force.

Official reference: [SchedMD sbatch](https://slurm.schedmd.com/sbatch.html).
Site administrative force-requeue policy may override the request; no such
site policy is inferred from the supplied QOS name. No actual preemption
behavior is claimed. The existing no-repeat guards must remain intact.

Do not repeat upload/extraction/prepare. Await the admission output before the
held single submission. No submitted job or numerical outcome is known. All
NPAD actions remain human-executed. PR167, original files, v1–v4 and consumed
Windows evidence remain preserved. No agent remote action, h215 or merge.
