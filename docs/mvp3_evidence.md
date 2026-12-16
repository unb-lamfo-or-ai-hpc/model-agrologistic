# MVP3.0 results and evidence

The [article](https://unb-lamfo-or-ai-hpc.github.io/model-agrologistic/) presents the chronological research. The [separate supplement](https://unb-lamfo-or-ai-hpc.github.io/model-agrologistic/supplementary-review.html) gives the mathematics, data lineage and detailed results. Appendix G contains the chronological evidence. Use the [publication manifest](https://unb-lamfo-or-ai-hpc.github.io/model-agrologistic/publication-manifest.json) to identify the exact public source revision and file digests.

## Experiment design

The experiments use a warehouse-only network, 60 chronological months from January 2021 through December 2025, and two products. DET uses one realization. STO shares investment decisions across nine equally weighted scenarios and gives each scenario its own operating decisions.

- **`K`** scales the limits for new candidate capacity and eligible expansion. The reference search tests successive integer values in each mode and stops at the first independently validated P0 plan whose unmet demand and storage, reception and shipping exceedances are within tolerance in every scenario.
- **`beta`** sets a lower bound on domestic service over the horizon for each product and scenario.
- **`alpha`** caps exports as a share of available supply over the horizon for each controlled product and scenario.
- An opening indicator records a binary decision. Installed capacity is measured in positive tonnes at the candidate site. Independent validation also checks physical operation and the policy rows.

## Findings and interpretation

| Evidence | Result | Source |
| --- | --- | --- |
| h215 P0 reference | DET and STO first meet the P0 criterion at `K=4`. Both have 69 candidate opening indicators. DET installs positive capacity at 65 sites and STO at 69. | [Reference and policy accounting](evidence/mvp3_reference_alpha_beta_accounting_20261202.json), [A1–A5](evidence/mvp3_a1_a5_20261203/README.md) |
| Domestic service floors | The 90% and 95% floors are feasible in both modes at `K=1` with penalized emergency capacity available and the export ceiling inactive. | [Four beta cases](evidence/mvp3_beta_K1_all_four_summary_20261203.json) |
| Export policies and reuse | The 60% and 50% ceilings were tested at `K=4`. The stricter policy retains substantially more soybean stock. The eight P5–P8 certificates reuse original vectors and bounds. The h215 study has 16 unique accepted vectors. | [A1–A5 tables and reuse certificates](evidence/mvp3_a1_a5_20261203/README.md) |
| Scale assessment | STO/P0/`K=4` at h300, h400 and h500 gives full domestic service and satisfies all four P0 tolerances in each of nine scenarios. Positive capacity is installed at 138, 206 and 251 candidates, respectively. | [Scale synthesis and per-case receipts](evidence/mvp3_sto_scale_synthesis_20261207.json) |

The comparison of observed plans screens policy admissibility before testing dominance. It uses cost, service and capacity penalties with reconstruction intervals. The result applies to the evaluated mode, policy menu and observed vectors. An unresolved interval comparison establishes no dominance relation. The objective gap certifies quality for the penalized model objective.

The fixed `K=4` scale study tests a research reference for the represented populations. A real investment appraisal would require local calibration of costs, handling coefficients and penalty assumptions.

## Computational resources

The [h215 resource records](evidence/mvp3_resources_20261205/README.md) distinguish the memory-censored STO/P0/K2 attempt from the accepted retry. The instrumented K2 replication supplies a separate telemetry observation for the same scientific case. The [scale synthesis](evidence/mvp3_sto_scale_synthesis_20261207.json) records the accepted h300–h500 AMD sequence. The h215 Intel reference used a different memory allocation, so the runtime and memory comparisons are descriptive across configurations.

Resource records separate wall time by observed phase, solver runtime, elapsed Slurm time, declared solver threads, requested CPU allocation and observed memory measures. Times to 10%, 5%, 1% and 0.01% refer to the scalar objective gap. Missing milestones remain censored. Application RSS samples, whole-step Slurm MaxRSS, cgroup peaks and Gurobi allocator statistics have different scopes. A missing phase timer or peak estimate remains unobserved.
