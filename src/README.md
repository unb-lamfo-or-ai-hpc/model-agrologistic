# Implementation architecture

The [MVP3.0 methods and evidence guide](../docs/mvp3_evidence.md) describes the chronological warehouse-only experiments and their scientific claims. User-facing commands are in [scripts](../scripts/README.md). Python source is organized by responsibility.

| Layer | Main modules | Responsibility |
| --- | --- | --- |
| Data and lineage | [`model_data.py`](logic/model_data.py), [`excel_loader.py`](logic/excel_loader.py), [`effective_baseline.py`](logic/effective_baseline.py) | Load, check and seal model inputs and coefficient identities. |
| Chronology and profiles | [`mvp3_chronology.py`](logic/mvp3_chronology.py), [`mvp3_s1i.py`](logic/mvp3_s1i.py) | Establish month order before constructing inventory balances and cumulative availability. Apply the declared K and profile to a sealed case and maintain separate decision ledgers by mode. |
| Native model | [`native_effective.py`](logic/native_effective.py), [`optimization_gurobipy.py`](logic/optimization_gurobipy.py), [`optimization_gurobipy_stochastic.py`](logic/optimization_gurobipy_stochastic.py) | Apply the native case configuration and build the shared DET/STO formulation. DET embeds one realization. STO shares the investment decisions across scenarios. |
| Validation | [`solution_validation.py`](logic/solution_validation.py), [`effective_policy_validation.py`](logic/effective_policy_validation.py) | Reconstruct physical balances, capacity, costs and policy compliance from returned decisions in their original units. |
| Observation and custody | [`resource_telemetry.py`](logic/resource_telemetry.py), [`model_lifecycle.py`](logic/model_lifecycle.py), [`run_integrity.py`](logic/run_integrity.py) | Record phases, resource samples, solver observations, cleanup and artifact identities. |
| Reporting and language | [`visualization/`](visualization/), [`locales/`](locales/README.md) | Support the presentation of evidence and maintain stable translation keys. |

## Contracts worth knowing

The [K ledger](logic/mvp3_s1i.py) accepts only the next active K for a sealed input and source identity. It stops a mode at the first satisfactory validated P0 result. A missing vector or unproven terminal status leaves the sequence unresolved.

The policy assembly and policy validation use separate inputs. [Pyomo policy construction](logic/effective_policy.py) and [native policy construction](logic/native_effective.py) constrain product-by-scenario horizon totals. The validator reconstructs those totals from the exported flows and shortages. Its conservative allowance for sparse omitted values matters near a policy threshold.

A candidate with no positive installed static capacity cannot use emergency handling as a substitute for activation. Binary opening counts and installed capacity are distinct in the model and the reported results.

Telemetry samples have application phases and clocks. Solver quality, declared threads and resource limits belong to their own measurement scopes. See the [resource evidence](../docs/evidence/mvp3_resources_20261205/README.md) for coverage and units.

The effective source identity hashes Python modules under `src/logic`, including docstrings and comments. Reuse accepted artifacts with the source identities recorded in their receipts. The [experiment catalogue](../experiments/README.md) identifies the earlier Pyomo, SCIP and other solver cohorts and their own qualification scope.
