# Chronological h215 computational resources

The two resource tables in machine-readable form cover the sixteen accepted
original vectors and the retained memory-censored STO/P0/K2 attempt.
Each row identifies a reviewed job, archive digest and native log digest.
The collector reads byte-verified originals and never starts an optimization.
STO/P0/K2 jobs 2305552 and 2306130 report separate attempts.

Application wall time, solver runtime and Slurm elapsed time refer to
different clocks. Load, pre-native and post-native intervals use archived
application events. Build, optimization and extraction use the recorded
phase timers in the result metadata. The `worker_elapsed_s` value
retains each runner's recorded clock: P0 starts before model construction
and records through result and ledger writing, alpha starts at worker
entry and records through result writing, and beta starts before model
construction and records through beta classification before writing.
Slurm elapsed time is the common whole-job measure. The pre-native window includes build,
and the post-native window includes extraction. Presolve and root times
are nested native log measurements. A compiler or sampling phase with
no timer remains null. No returned record isolates validation or writing
time, and none contains sufficient RSS samples to report per-phase peaks.

All archives retain the native thread ceiling of 32 and barrier count of
29. The sixteen completed logs report 32 as the final native thread count.
Slurm CPU allocation and thread declarations are reported separately.
Step MaxRSS in GiB covers the whole step. Gurobi peak memory in decimal GB
describes the solver's allocator. A missing terminal solver metric for the
memory stop remains null.

The quality thresholds of 10%, 5%, 1% and 0.01% refer to the scalar
objective. The first printed progress line whose percentage plus half a
display unit falls within the threshold supplies an observed second.
Terminal certification uses the full relative gap and the recorded native
runtime when the log cannot resolve the threshold. An observation locates
when the evidence establishes attainment. The actual crossing can precede
the line. The table retains all four basis fields and preserves absent
certification for the OOM attempt at 0.01%.

For local replay, run `scripts/collect_mvp3_editorial_resources.py` with
`--archives` pointing to the original archive directory and `--output`
pointing to a review directory. Run `scripts/render_mvp3_resource_tables.py`
on the versioned receipt before building the supplement. The original
archive/log content stays in its established custody.
