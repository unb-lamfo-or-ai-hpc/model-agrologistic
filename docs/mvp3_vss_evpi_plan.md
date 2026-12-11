# Optional VSS and EVPI analysis for MVP3.0

This document describes the optional workflow and its completed h215/P0/K4 study. The study comprises ten accepted new runs and two accepted references reused after an input-equivalence check.

## Entry points and compatibility

Keep the validated `src/logic/optimization.py` byte-for-byte identical to the `develop` baseline. The existing entry points continue to solve DET and STO as before. `scripts/run_mvp3_vss_evpi.py` is a separate, opt-in entry point with two paths:

- **Offline analysis** reads compatible, independently validated artifacts and summarizes objective bounds. It lists missing components and exits with a partial report when applicable. It never imports Gurobi or starts a job.
- **Explicit solving** evaluates missing components using the native MVP3 formulation and independent validation. It writes to a dedicated experiment directory with a case manifest and resumable receipts. Reuse the existing model builders and result tools. For fixed investment in EEV, apply the fixing to the built model through the optional runner or a narrowly scoped companion adapter.

The [original implementation](https://github.com/unb-lamfo-or-ai-hpc/model-agrologistic/commit/8dde77c5dc6079e2506e1999d5e86bf0adb87f76) provides the RP, EV, EEV, and WS sequence. The [resumable workflow](https://github.com/unb-lamfo-or-ai-hpc/model-agrologistic/commit/a31ddab396910c165dbf1bd72650b57be2416afa) and [bound arithmetic](https://github.com/unb-lamfo-or-ai-hpc/model-agrologistic/commit/cf5e0b63792c471b088f87a9de2751035e8b9fae) provide patterns for partial runs and gap-aware reporting. The historical objective values and case artifacts belong to their original formulation.

## First study: h215/P0/K=4

1. **Freeze the comparison.** Match the W network, chronological months, scenario weights, capacity limits, objective coefficients, and physical validation. Use the same scalar objective, including the four P0 penalties. Record economic costs and physical violations separately to explain any difference in that objective.
2. **RP and EV.** Reuse the accepted STO vector and its objective bound when the contract matches. Construct the expected-value instance by weighting the primitive scenario inputs and rederiving chronology-dependent bounds. Compare the resulting model inputs with those of the accepted DET case before reusing its first-stage vector as EV. Solve EV only if matching evidence is missing. Record how the EV plan was selected. If EV stops with an unresolved gap, identify the resulting comparison as conditional on the chosen EV plan. If equivalent EV plans matter, report the tie-breaking rule and its effect.
3. **EEV.** Fix every investment variable and indicator at the selected EV plan, including openings, installed capacity, expansion, and bulk conversion. Evaluate the optimal operating response across the original scenarios, counting first-stage cost once and weighting operating costs and penalties. Use scenario-wise recourse if independence after fixing is verified, or the fixed-investment extensive form otherwise. Distinguish a validated incumbent, proven infeasibility, and termination without a usable vector.
4. **WS.** Evaluate nine independent single-scenario problems with first-stage choices free. Reuse a central-scenario vector and bound only after verifying equivalence to the corresponding single-scenario model. Aggregate each available lower bound and incumbent with the original weights. Keep any unresolved scenario visible and preserve its valid partial evidence.
5. **Report.** For minimization, use `VSS = EEV - RP` and `EVPI = RP - WS`, with `WS <= RP <= EEV` for the comparable problems. For objective intervals `[L, U]`, difference intervals are `[L_EEV - U_RP, U_EEV - L_RP]` and `[L_RP - U_WS, U_RP - L_WS]`. Attach the source, bounds, native status, gap, and independent validation to each component. Mark incomplete comparators and intervals that overlap zero. Investigate materially negative certified intervals before interpreting their magnitudes.

## Completed h215/P0/K4 study

| Quantity | Objective interval (billion BRL) |
|---|---:|
| Expected wait-and-see (WS) | 385.382648–385.404486 |
| Recourse problem (RP) | 388.732459–388.746932 |
| Expected performance of the selected EV investment (EEV) | 450.769118–450.769118 |
| VSS for the selected EV investment | 62.022186–62.036659 |
| EVPI | 3.327973–3.364285 |

Both metrics use the P0 objective with its four penalties. The intervals
apply to h215, the W network, the 60 monthly periods and the nine
equiprobable trajectories. The positive EV gap limits the VSS claim
to the independently validated EV investment evaluated in EEV.
In all nine trajectories, both EEV and RP delivered full domestic
service. RP removed 1.463 million expected tonne-periods of static
emergency capacity within tolerance. The incumbent comparison adds
BRL 3.823 billion in economic cost and removes BRL 65.845 billion from
the static penalty when moving from EEV to RP.

The [component records](evidence/mvp3_s6_20261211/component-bounds.csv)
identify the job, scenario, probability, status and bounds.
The [machine-readable summary](evidence/mvp3_s6_20261211/summary.json)
retains archive digests for the ten runs and the reused references,
the study and EV-plan digests, and the cost and emergency-capacity
breakdowns. Those tables support the article and Appendix G.

## Verification and reporting

- Use focused local tests for archive matching, nonuniform probability weights, fixed first-stage completeness, objective accounting, interval arithmetic, and missing or censored outcomes. Check the `optimization.py` Git blob against the base and run suitable existing solver-free regressions.
- Inventory the archived components first. Decide which qualified native solves are necessary after that inventory. Scientific CLI execution and merge remain subject to the author's approval.
- Keep the original optimization and optional analysis separately reproducible. The article and Appendix G describe the h215 experiment, its bounds and measurement coverage.

## Historical CPU telemetry

The archived instrumented cases also provide the sampled maximum number of threads present in the Python root process and the Slurm step's `TotalCPU / Elapsed` mean CPU equivalents. The existing time series includes `process_tree_cpu_seconds` for a future offline estimate by phase when samples cover the phase. Compute CPU-time changes over elapsed wall time for valid sample windows and report coverage. The aggregate data support CPU occupancy estimates and the log identifies Gurobi's reported thread counts. Per-thread CPU attribution requires per-thread CPU counters linked to the solver process and phase.

## Per-thread measurements for the VSS and EVPI experiments

Plan a telemetry pilot alongside the first required native solve, then apply the qualified sampling to the remaining EV, EEV, or WS solves that require execution. At timestamped intervals, capture cumulative user and system CPU time by OS thread ID for the solver process and relevant child processes. Align samples with application phases and the native log. Preserve the sampling interval, coverage, overhead, and any windows with incomplete data.

For each phase, report the number of threads that accrued CPU time per sampling window and the mean CPU equivalents. Attribute activity specifically to Gurobi only where thread identity is supported. Record any reused artifact with its original telemetry coverage. Compare sampling coverage and overhead during the pilot before using the measurements for cross-run comparisons.

## Running the optional workflow

Use the verified h215 normalized bundle and, when available, the accepted P0/K4 archives. Prepare the study on the host where solves will run so that its recorded bundle path is valid.

~~~bash
python -I -B scripts/run_mvp3_vss_evpi.py prepare \
  --bundle "$BUNDLE" --study "$STUDY" \
  --rp-archive "$STO_K4_TGZ" --det-archive "$DET_K4_TGZ"
python -I -B scripts/run_mvp3_vss_evpi.py report --study "$STUDY"
~~~

Preparation and reporting work offline without Gurobi. Archive arguments are optional. Preparation accepts only the pinned, independently validated reference archives when supplied, then matches the original ordered input and recorded chronology against each proposed use. The normalized h215 bundle checked during development matched the STO reference to RP and the DET reference to the central WS case (`ws-05`). The expected-value input did not match the DET archive's exact input identity, so EV is the first additional solve. EEV depends on the selected validated EV plan. The eight remaining WS cases can be evaluated independently. All cases remain at P0/K4.

The runner executes one component per invocation inside a Linux Slurm compute step with Python 3.13 and Gurobi 14.0.0. The approved reference solver parameter profile is reused. Enter an active allocation with sufficient wall time and memory before running the following example after author approval.

~~~bash
srun python -I -B scripts/run_mvp3_vss_evpi.py solve \
  --study "$STUDY" --case ev --attempt pilot-01 \
  --license-file "$GUROBI_LICENSE" --thread-sample-seconds 1 \
  --ack MVP3_ONE_VALUE_OF_INFORMATION_CASE
~~~

The runner accepts case identifiers `rp`, `ev`, `eev`, and `ws-01` through `ws-09`. The report identifies reusable and missing cases. The `study.json` manifest gives the original scenario attached to each WS case. The supervisor passes the license to the worker environment. Every attempt uses a new directory. A failed attempt and a changed EV plan retain their original evidence. The offline report associates EEV results with the selected EV vector's digest and combines trusted one-sided bounds from compatible attempts. Store the full solution, logs and telemetry in the experiment's research storage.

### Reading the thread pilot

- `threads.jsonl` retains raw snapshots from the worker and its observed descendants. Each row in a snapshot includes PID, TID, thread start time, and cumulative user and system CPU ticks. The observer runs in the supervising process and samples independently of Python work in the worker.
- `thread-summary.json` joins the snapshots to the phase boundaries in `resources/solver_progress.csv`. It reports complete and incomplete windows, covered wall time, peak count of threads that accrued CPU time during a complete window, mean CPU equivalents over covered time, and observer CPU and inspection wall time. Windows crossing phase boundaries are excluded. Thread creation or exit, counter resets, missing reads, and sampling gaps limit coverage. The reported observer cost characterizes measurement overhead in the supervisor.
- `resource-summary.json` preserves the Gurobi log declarations and gap milestones alongside the existing time and memory telemetry. Use the native log and callback events as context for OS activity. The thread count is activity over a sampling interval, with worker and descendant threads included. Solver-specific thread attribution requires additional evidence.
- Review the pilot's coverage, sampling gaps and observer cost before choosing the interval for later runs. Original reused archives retain their own telemetry coverage and never inherit the pilot's measurements.

### Reading the completed resource tables

The [phase table](evidence/mvp3_s6_20261211/phase-resources.csv) reports elapsed
time, sampled process-tree RSS, CPU coverage and active thread IDs where
observed. `worker_phase_and_samples` identifies the ten instrumented cases.
`archived_phase_timing` identifies the older phase clocks for RP and WS-05.
Empty cells mark unavailable measurements. Read the named phases individually
and use `job_wall_s` or `step_wall_s` for end-to-end elapsed time.

The [run table](evidence/mvp3_s6_20261211/instrumented-runs.csv) distinguishes
Slurm CPUs, worker CPU affinity, the Gurobi header, barrier and terminal
thread declarations, and observed CPU activity. CPU equivalents divide
CPU seconds by elapsed seconds in complete windows. A thread ID is active
if it accrued CPU during the window. Thread IDs can take turns on the same
CPU within a window. Solver peak memory, Slurm step MaxRSS and sampled
phase RSS cover different sources. The EEV step MaxRSS is 21.15 GiB,
the solver peak is 15.41 GiB, and sampled validation RSS peaks at 21.13 GiB.

The [gap table](evidence/mvp3_s6_20261211/gap-milestones.csv) retains the first
observations at 10%, 5%, 1% and 0.01% relative gap. The `native_callback` rows
use the solver callback clock. The `rounded_log` rows preserve the time
resolution of the two historical logs. GRBLogTools 4.0.1 parsed the
preserved native logs offline for root and node progress and summary
fields. The measured per-thread CPU activity comes from the OS counters
in `threads.jsonl` and their alignment with the worker phase boundaries.
