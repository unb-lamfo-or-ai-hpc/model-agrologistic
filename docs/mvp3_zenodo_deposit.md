# Agrologistic MVP3.0 dataset for Zenodo — 12 December 2026

Use a dedicated MVP3.0 dataset record for the chronological results.
The [v0.2.0 input record](https://doi.org/10.5281/zenodo.22751909) is
referenced for provenance. A dedicated record keeps the published
MVP3.0 analytical dataset distinct from its historical inputs.
[Zenodo record guidance](https://help.zenodo.org/docs/deposit/about-records/)

## Recommended file set

The [reconciled manifest](../data/manifests/mvp3_zenodo_candidate_20261212.json)
lists 19 data files, comprising the two full source XLSX workbooks, one
case-control table and 16 previously selected derived outputs. The 11 entries from
the [7 December inventory](../data/manifests/mvp3_zenodo_candidate_20261207.json)
are retained byte for byte and still match `develop`. The five additions
cover the [h215/P0/K4 value-of-information study](https://github.com/unb-lamfo-or-ai-hpc/model-agrologistic/pull/180).
They document the components and their limits, the decomposition of expected
cost and emergency capacity, resource measurements by run and phase, and all
48 observed gap milestones.

| Evidence | Selection |
| --- | --- |
| MVP3.0 inputs | `agrologistic_effective_baseline_v2.xlsx` and `agrologistic_warehouse_registry_v2.xlsx`, included as the complete original workbooks |
| Executed controls | `mvp3_case_controls.csv` gives alpha, beta, K and provenance for accepted, reused and censored cases |
| Agricultural balances and policy | h215 A1–A3 aggregates, A5 conditional comparisons, admissible menus, interval screens and P5–P8 reuse certificates |
| Computational comparison | h215 resource observations including the censored attempt, chronological STO/P0/K4 scale synthesis and S6 phase and run measures |
| Stochastic planning | Nine wait-and-see contributions, reused RP and WS-05 references, the selected EV investment evaluation and bounds for VSS and EVPI |
| Source lineage | Original input records, retained research artifacts and study outputs referenced through their existing identifiers |

The scope excludes MVP2 experiments, copies of the historical input deposit,
other source workbooks and registries, routing matrices, arc-level flows,
warehouse-level decisions, full solver logs and credentials. Manuscripts,
slides and code are available through their own research channels. A4
warehouse-level rows remain in the original research evidence. The aggregate
archive contains the validation and source identities needed to trace them.

## Draft record metadata

| Field | Candidate value |
| --- | --- |
| Title | Agrologistic MVP3.0 — Chronological grain logistics results for Brazil |
| Resource type | Dataset |
| Coverage | January 2021 through December 2025, Brazilian soybean and maize networks |
| Description | Two original MVP3.0 input workbooks and validated results for h215 DET/STO and h300–h500 STO/P0/K4, including policy contrasts, computational resources, and VSS and EVPI at h215/P0/K4 |
| Keywords | grain logistics, warehouse network design, soybean, maize, stochastic programming, value of information, computational resources |
| Related records | Project repository, MVP3.0 article when available, historical input DOI as a provenance reference |
| Creators and license | To be confirmed by the authors before deposit |

Rebuild the derived files using `source_commit` and `origin`. Read the
original Git blob and verify its blob ID, byte count and SHA-256.
For the two original workbooks, verify the byte count and SHA-256 against
the [workbook qualification record](evidence/workbook_v2_qualification_20261124.json).
Use `file` as the archive member name and include the manifest and
[dataset README](../data/mvp3_zenodo/README.md). A source-level change calls
for reviewing the affected entry and rebuilding the package. S6 entries
cite the exact snapshot of draft PR #180 for comparison with the approved
edition after coauthor review. The baseline workbook defines the neutral
configuration in `Controls` and `ParameterTemplate`. Its original bytes
are traceable to the runs. The [case-control table](../data/mvp3_zenodo/mvp3_case_controls.csv)
records the actual parameter settings alongside these originals. Blank
alpha or beta denotes a disabled constraint. At h215, K=4 is the neutral
experimental reference. A full rerun uses separately versioned OSRM
routing data and the recorded execution configurations.

In Zenodo, use **New upload**, select **Dataset** and upload the candidate
ZIP to a separate record. Fill in the authors and other metadata, relate the
historical input DOI as a provenance reference, and save the draft before
publication. [Zenodo upload guide](https://help.zenodo.org/docs/deposit/create-new-upload/)

The dataset license is a separate author decision governed by the rights in
the source material. The repository's software license does not establish
all redistribution rights for these derived data. Confirm attribution, reuse
terms and deposit authorization before uploading. [Project data terms](../data/README.md) · [Zenodo deposit policies](https://about.zenodo.org/policies/) · [Zenodo license guidance](https://help.zenodo.org/docs/deposit/describe-records/licenses/)
