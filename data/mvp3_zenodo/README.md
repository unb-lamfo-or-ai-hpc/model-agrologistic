# Agrologistic MVP3.0 — candidate research dataset

This dataset documents two-stage stochastic soybean and maize warehouse
planning in Brazil from January 2021 through December 2025. The two v3
workbooks contain the base MVP3.0 input data and the reviewed case controls.
The derived evidence supports examination of service, costs, policy choices,
scale effects and computational effort.

## Contents

| Group | Files | Evidence |
| --- | ---: | --- |
| MVP3.0 input workbooks | 2 | Effective baseline and warehouse registry, both at v3 |
| Case controls | 2 | Base campaign and S8 catalogs, with original jobs and the applied values of alpha, beta and K |
| h215 balances, costs and penalties | 4 | A1 horizon and A2 monthly accounts, A3 monetary components and physical penalty quantities |
| h215 policy comparisons | 5 | A5 conditional contrasts and reconstructed intervals, admissible menus, interval screens and eight P5–P8 reuse certificates |
| h215 computational resources | 1 | Retained accepted and censored attempts, time to quality, threads and memory |
| Chronological STO scale assessment | 1 | P0/K=4 results for h215, h300, h400 and h500, with validation and resource provenance |
| h215/P0/K4 value of information | 5 | S6 component bounds, VSS and EVPI summary, run and phase telemetry, and observed gap milestones |
| S8 scale evidence | 3 | h500 K1/K4 comparison, h600 K1 v4 validation and telemetry, and h500 K4–h700 K1 comparison |
| Scale figure data | 2 | Observed economic costs, installed capacity by state and common-ceiling map totals |

The h215 policy campaign contains 16 original validated vectors and eight
reuse certificates. The scale assessment compares configurations as observed.
Intel h215 and AMD h300–h500 have distinct computing configurations. The S6
study includes ten new instrumented runs and two reused MVP3.0 references.
Its VSS interval is conditional on the selected EV investment. Both VSS and
EVPI are expressed in the penalized planning objective. Gap source fields
distinguish native callbacks from rounded historical log observations.

Costs are in Brazilian reais in fields marked `BRL`. Read the units in each
table for physical quantities, elapsed time, memory and gap. Static capacity
exceedance is measured in tonne-periods. Reception and shipping exceedances
are measured in tonnes. In the S6 phase table, empty observations mark
unavailable measurements. Job identifiers and archive digests refer to
original execution records. For h600 K1, the study uses the accepted v4
incumbent from job 2346064. Expected unmet demand and emergency storage
remain positive. h700 K1 meets all four physical tolerances in all nine
scenarios. The case records distinguish physical qualification from the
relative gap on the penalized objective.

## Provenance and scope

`manifest.json` identifies the provenance, byte count and SHA-256 of each
of the 25 data files. All 19 data files from the preceding v3 candidate
retain their exact bytes. The six S8 additions have their own source
identities. The [CEA sources](https://github.com/unb-lamfo-or-ai-hpc/model-agrologistic/tree/4123af1288eec47e07850410a6f6cf1d061f2cad/manuscript/cea-review)
document the scale results and their interpretation.

The effective baseline's `Controls` and `ParameterTemplate` sheets
define the neutral setup (K=1, alpha and beta disabled). The
`mvp3_case_controls.csv` table gives the values associated with each reported
case. The separate `mvp3_s8_case_controls.csv` extends that catalog to
the S8 observations. Alpha limits cumulative exports relative to exogenous supply. Beta
requires cumulative domestic service as a share of demand. Both apply by
product and scenario. A blank fraction denotes a disabled constraint. K
scales candidate installation and existing expansion ceilings once. The
workbooks document the original inputs and carry the frozen v2 workbook
hashes. S8 uses separately sealed case inputs and road graphs, identified
by the evidence records.

The existing Agrologistic v0.2.0 DOI is cited for historical input lineage.
MVP2 artifacts, other source workbooks and registries, routing matrices,
arc-level flows, warehouse-level decision vectors, full solver logs and
credentials are outside this candidate dataset. A full solver rerun also
uses the separately versioned OSRM routing data and run settings.

Deposit authorization, creator and contributor roles, and the dataset
license remain pending.
