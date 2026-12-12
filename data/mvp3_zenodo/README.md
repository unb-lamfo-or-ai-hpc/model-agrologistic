# Agrologistic MVP3.0 — candidate research dataset

This dataset documents the chronological warehouse logistics experiments for
soybean and maize, from January 2021 to December 2025. It includes the two
original MVP3.0 input workbooks in full and supports inspection of balances,
policy comparisons and computational measurements. Separate research records
identify the routing data and original solver vectors.

## Contents

| Group | Files | Evidence |
| --- | ---: | --- |
| Original MVP3.0 inputs | 2 | Effective baseline workbook and warehouse registry workbook, original XLSX files |
| Case controls | 1 | Actual alpha, beta and K for the reported cases, including reference reuse and the censored run |
| h215 balances, costs and penalties | 4 | A1 horizon and A2 monthly accounts, A3 monetary components and physical penalty quantities |
| h215 policy comparisons | 5 | A5 conditional contrasts and reconstructed intervals, admissible menus, interval screens and eight P5–P8 reuse certificates |
| h215 computational resources | 1 | Retained accepted and censored attempts, time to quality, threads and memory |
| Chronological STO scale assessment | 1 | P0/K=4 results for h215, h300, h400 and h500, with validation and resource provenance |
| h215/P0/K4 value of information | 5 | S6 component bounds, VSS and EVPI summary, run and phase telemetry, and observed gap milestones |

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
original execution records.

## Provenance and scope

`manifest.json` identifies the provenance, byte count and SHA-256 of each
of the 19 data files. The 16 previously selected outputs retain their exact bytes and
Git blob identifiers. The five S6 exports carry their source snapshot
from draft PR #180. The two original XLSX files retain all sheets and
match the hashes in the workbook qualification record. The README and
manifest accompany the data as documentation.

The effective baseline's `Controls` and `ParameterTemplate` sheets
define the neutral setup (K=1, alpha and beta disabled). The
`mvp3_case_controls.csv` table gives the values associated with each reported
case. Alpha limits cumulative exports relative to exogenous supply. Beta
requires cumulative domestic service as a share of demand. Both apply by
product and scenario. A blank fraction denotes a disabled constraint. K
scales candidate installation and existing expansion ceilings once.

The existing Agrologistic v0.2.0 DOI is cited for historical input lineage.
MVP2 artifacts, other source workbooks and registries, routing matrices,
arc-level flows, warehouse-level decision vectors, full solver logs and
credentials are outside this candidate dataset. A full solver rerun also
uses the separately versioned OSRM routing data and run settings.

Deposit authorization and the dataset license remain pending.
