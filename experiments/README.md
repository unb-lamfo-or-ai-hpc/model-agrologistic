# Experiment catalogue

Use the [MVP3.0 evidence guide](../docs/mvp3_evidence.md) to locate accepted results and the [reproduction guide](../docs/mvp3_reproduction.md) to qualify an environment. Experiment definitions describe a requested case. Validation, status, resource use and completion are recorded in the terminal evidence.

| Family | Cases and interpretation | Recipe and records |
| --- | --- | --- |
| h215 neutral reference | P0, DET and STO. Mode-specific K sequences end at the first satisfactory independently validated result. Both references close at K4. | [Chronological P0 recipe](../docs/mvp3_single_case_v2_manual_20261201.md), [reference record](../docs/evidence/mvp3_reference_status_20261201.json) |
| h215 beta frontier | Four cases at K1 without an export ceiling. The beta service floors use penalized emergency capacity. | [Four-case recipe](../docs/mvp3_beta_four_K1_manual_20261202.md), [accepted returns](../docs/evidence/mvp3_beta_K1_all_four_summary_20261203.json) |
| h215 alpha and combined policies | DET and STO at K4. Eight combined-policy records use previously accepted vectors and bounds. | [Policy recipe](../docs/mvp3_policy_manual_20261202.md), [A1–A5 and reuse certificates](../docs/evidence/mvp3_a1_a5_20261203/README.md) |
| Instrumented STO/P0/K4 scale | h300, h400 and h500 run in sequence, retaining separate case identities and resource and quality observations. h215 provides a separately configured reference. | [Scale recipe](../docs/mvp3_sto_scale_manual_20261206.md), [accepted scale synthesis](../docs/evidence/mvp3_sto_scale_synthesis_20261207.json) |
| Instrumented h215 STO/K2 replication | Dedicated telemetry comparison with the accepted K2 attempt. Its pinned ledger exception belongs to this one case. | [Replication recipe](../docs/mvp3_sto_k2_telemetry_manual_20261205.md) |

Check the original mode, population, topology, K, policy, calendar, solver runtime and archived input identity before comparing results. Keep the returned solver status and independent-validation result together. Record a new attempt and output path for a retry.

## Historical configurations

The [MVP2 scalar template](mvp2_scalar_template.yaml), earlier YAML configurations and [historical benchmark controls](../benchmark/README.md) retain their original scientific scope. Use their corresponding Git revision, artifact identities and interpretation. The [PR157 sources](../manuscript/author-review/README.md) describe the earlier hardware, native and common-Pyomo solver studies.
