# Agrologistic MVP3.0 dataset candidate for Zenodo

The candidate accompanies the CEA edition integrated in
[PR #185](https://github.com/unb-lamfo-or-ai-hpc/model-agrologistic/pull/185).
It covers the 60-month soybean and maize analyses in Brazil. The
[historical v0.2.0 record](https://doi.org/10.5281/zenodo.22751909) remains
a provenance reference.

## Package for review

The [current manifest](../data/manifests/mvp3_zenodo_candidate_v3_s8.json)
lists 25 data files. The ZIP also contains a README and a copy of the
manifest. The preceding v3 candidate contributes 19 byte-identical files.
The six S8 additions refer to the integrated [CEA evidence](../manuscript/cea-review).

| Evidence | Files and scope |
| --- | --- |
| MVP3.0 inputs | The complete effective baseline and warehouse registry at v3. Both have a `Case_Controls` sheet. The manifest records the original frozen v2 identities used for solving. |
| Case controls | The [base catalog](../data/mvp3_zenodo/mvp3_case_controls.csv) has 40 records. The [S8 catalog](../data/mvp3_zenodo/mvp3_s8_case_controls.csv) adds three STO/P0/K1 jobs, with alpha and beta disabled. |
| Agricultural balances and policy | h215 balances and costs, A5 conditional comparisons, admissible menus, interval screens and P5–P8 reuse certificates. |
| Computational evidence | h215 resource observations, the STO/P0/K4 campaign through h500, and time and memory by phase for h600 v4. |
| Stochastic planning | h215/P0/K4 value-of-information components, VSS and EVPI, and the provenance and measured resources of the component solves. |
| Scale and geography | Validated h500/K1–K4, h600/K1 v4 and h700/K1 evidence, with state-level totals and observed cost and installation values for the CEA figures. |

The h600 v4 vector passed independent validation and retains domestic
shortage and emergency storage. The h700 K1 vector meets all four physical
tolerances in the nine scenarios. The controls catalog and evidence files
identify the population, input digest, job and original archive for the
scale results. The workbooks and aggregates support review of the published
comparisons. A full solver rerun also requires the sealed S8 inputs and
selected road graphs identified in the case evidence.

The ZIP excludes MVP2 experiment outputs, copies of the historical
deposit, full road matrices, arc-level flows, solver vectors and original
logs. It carries no credential, license file, manuscript PDF or slide deck.
The [earlier candidate inventory](../data/manifests/mvp3_zenodo_candidate_20261212.json)
remains available for provenance.

## Verification and version identity

| Item | Reviewed value |
| --- | --- |
| Candidate ZIP | `Agrologistic-MVP3-Zenodo-Candidate-v3-S8-PR181.zip` |
| ZIP SHA-256 | `34ec7007b463a136a4ec4bd28ff53763a66502a711c726252270c7bc440359ae` |
| Integrated CEA evidence | `4123af1288eec47e07850410a6f6cf1d061f2cad` |
| Members | 25 data files plus the README and manifest |

The verification checks the complete archive, member names, byte counts
and SHA-256 values. Both workbooks preserve all sheets and their prior v3
bytes. The package audit found 21 visible sheets in the baseline workbook
and four in the registry. Both contain `Case_Controls`. Neither workbook
contains a VBA project, external workbook link part or embedded payload.
This is a structural check. Source terms and any field-level restrictions
still govern redistribution. For Git-backed files, use the manifest to
read the exact source blob. The S8 catalog is derived from the case
register and carries its own blob identifier.

## Metadata for the existing draft

| Field | Candidate value |
| --- | --- |
| Title | Agrologistic MVP3.0 — Brazilian grain-storage network planning data |
| Resource type | Dataset |
| Temporal and geographic coverage | January 2021 through December 2025, Brazil |
| Description | Two v3 input workbooks and validated aggregates for two-stage stochastic soybean and maize storage planning. The records cover h215 policy and value-of-information analyses, common-ceiling comparisons through h500, and validated h500, h600 and h700 scale observations. |
| Keywords | Grain logistics, warehouse network design, soybean, maize, two-stage stochastic programming, value of information, computational resources |
| Related records | Agrologistic code repository, the CEA edition and the historical input DOI as a provenance relation |
| Authors, contributors and license | Confirm creator order, contributor roles, affiliations and ORCIDs, and the permitted dataset license with the authors |

The researcher reported reserved DOI `10.5281/zenodo.25124532` for the
[existing draft](https://zenodo.org/uploads/25124532). Use that draft for
the approved replacement package. Review creator and contributor metadata
and source-specific provenance, attribution, license and private fields
before publication. The project's software license covers its own stated
scope. The [project licensing guide](../LICENSING.md) records separate
terms for data and upstream assets. Once published, compare the public ZIP
and metadata against the approved receipt before updating the article's
data availability statement.
