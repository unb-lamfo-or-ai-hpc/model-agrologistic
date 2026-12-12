# Agrologistic MVP3.0 dataset for Zenodo — 12 December 2026

Use a dedicated MVP3.0 dataset record for the chronological results.
The [v0.2.0 input record](https://doi.org/10.5281/zenodo.22751909) is
referenced for provenance. A dedicated record keeps the published
MVP3.0 analytical dataset distinct from its historical inputs.
[Zenodo record guidance](https://help.zenodo.org/docs/deposit/about-records/)

## Recommended file set

The [reconciled manifest](../data/manifests/mvp3_zenodo_candidate_20261212.json)
lists 16 derived data files. The 11 entries from
the [7 December inventory](../data/manifests/mvp3_zenodo_candidate_20261207.json)
are retained byte for byte and still match `develop`. The five additions
cover the [h215/P0/K4 value-of-information study](https://github.com/unb-lamfo-or-ai-hpc/model-agrologistic/pull/180).
They document the components and their limits, the decomposition of expected
cost and emergency capacity, resource measurements by run and phase, and all
48 observed gap milestones.

| Evidence | Selection |
| --- | --- |
| Agricultural balances and policy | h215 A1–A3 aggregates, A5 conditional comparisons, admissible menus, interval screens and P5–P8 reuse certificates |
| Computational comparison | h215 resource observations including the censored attempt, chronological STO/P0/K4 scale synthesis and S6 phase and run measures |
| Stochastic planning | Nine wait-and-see contributions, reused RP and WS-05 references, the selected EV investment evaluation and bounds for VSS and EVPI |
| Source lineage | Original input records, retained research artifacts and study outputs referenced through their existing identifiers |

The scope excludes MVP2 experiments, copies of the historical input deposit,
source workbooks and registries, routing matrices, arc-level flows,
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
| Description | Derived, validated results for h215 DET/STO and h300–h500 STO/P0/K4, including policy contrasts, solver resource observations, and VSS and EVPI at h215/P0/K4 |
| Keywords | grain logistics, warehouse network design, soybean, maize, stochastic programming, value of information, computational resources |
| Related records | Project repository, MVP3.0 article when available, historical input DOI as a provenance reference |
| Creators and license | To be confirmed by the authors before deposit |

Rebuild the package using each manifest entry's `source_commit` and `origin`.
Read the original UTF-8 blob, verify its Git blob ID, byte count and SHA-256,
and write it using `file` as the archive member. Include the manifest and the
[dataset README](../data/mvp3_zenodo/README.md). A source-level identity change calls for reviewing that entry
and rebuilding the package. S6 entries cite the exact snapshot of draft PR
#180 and can be checked against the edition approved after coauthor review.

The dataset license is a separate author decision governed by the rights in
the source material. The repository's software license does not establish
all redistribution rights for these derived data. Confirm attribution, reuse
terms and deposit authorization before uploading. [Project data terms](../data/README.md) · [Zenodo deposit policies](https://about.zenodo.org/policies/) · [Zenodo license guidance](https://help.zenodo.org/docs/deposit/describe-records/licenses/)
