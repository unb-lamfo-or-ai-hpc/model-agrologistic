# Inputs, results and reuse

The MVP3.0 experiments depend on the identity of the workbooks, facility registry, normalized bundles, route graph, ordered calendar and scenario definitions. An equal filename or facility count is insufficient to identify an input. Compare the recorded hashes and keys to the case receipt.

| Material | Where to start | Access and scope |
| --- | --- | --- |
| Effective inputs and coefficients | [Versioned manifests](manifests/README.md) | Verify original source hashes, effective coefficients, facility membership and normalization before constructing a case. |
| Chronological case identities | [Scale input receipts](../docs/evidence/mvp3_sto_scale_inputs_20261206.json) and [MVP3.0 evidence](../docs/mvp3_evidence.md) | Record the normalized-v2 bundle, calendar derivation, scenario set and model variant for each reproduction. |
| Public historical input deposit | [Zenodo v0.2.0](https://doi.org/10.5281/zenodo.22751909) and [distribution catalogue](manifests/research_data_distribution_v1.json) | The version DOI identifies the historical data release. Follow the catalogue for membership and file-level terms. |
| MVP3.0 derived results | [Candidate deposit inventory](manifests/mvp3_zenodo_candidate_20261207.json) and [published Appendix F](https://unb-lamfo-or-ai-hpc.github.io/model-agrologistic/supplementary-review.html) | The draft inventory covers eleven derived files. The separate MVP3.0 Zenodo deposit is pending. |
| Workbook schemas and map inputs | [Templates](templates/README.md) and [cartography](cartography/README.md) | Templates describe the input interface. Cartographic derivatives retain their recorded provenance and attribution. |

The chronological run records distinguish full road-distance matrices, selected admissible directed arcs and positive solution flows. They also distinguish model input bounds from installed capacity and actual facility use. Follow the [reproduction guide](../docs/mvp3_reproduction.md) when the original workbook or normalized bundle is available under its applicable terms.

Original project assets and third-party sources have separate [licensing and redistribution terms](../LICENSING.md). The published LaTeX package supplies manuscript dependencies. The evidence and data manifests identify the case inputs and access conditions for numerical reproduction.
