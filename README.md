# Model Agrologistic

Model Agrologistic is an academic research prototype for designing Brazilian grain-storage networks. It uses deterministic (DET) and two-stage stochastic (STO) mixed-integer linear programs to study where to open or expand warehouses and how to store and move soybean and maize under uncertain supply and demand.

MVP3.0 adds a chronological planning horizon and experimental controls for domestic service, exports and investment capacity. The research compares independently validated plans and records computational resources and the quality reached by the solver.

## Read the research

- [Article](https://unb-lamfo-or-ai-hpc.github.io/model-agrologistic/) and [supplement, Appendices A–G](https://unb-lamfo-or-ai-hpc.github.io/model-agrologistic/supplementary-review.html)
- [Complete editable LaTeX project](https://unb-lamfo-or-ai-hpc.github.io/model-agrologistic/editable-sources.zip)
- [MVP3.0 results and evidence](docs/mvp3_evidence.md), including the h215 policy experiments and the h300–h500 scale study

## Run a public check

Use Python 3.13 in a virtual environment and run these commands from the repository root.

```shell
python -m pip install -e ".[dev]"
python -m pytest -q tests/test_mvp3_chronology.py tests/test_mvp3_s1i_refusal.py
```

The installation includes the Gurobi Python package. The selected tests use small fixtures and mocked solver boundaries. They require neither a solver license nor access to a cluster. See the [reproduction guide](docs/mvp3_reproduction.md) for an installation without the native engine, requirements for licensed experiments, and offline analysis.

## Explore the repository

| If you want to | Start here |
| --- | --- |
| Find the methodology, results and published materials | [Documentation](docs/README.md) |
| Trace inputs, scenario definitions and experiment records | [Data](data/README.md) and [experiments](experiments/README.md) |
| Understand the implementation and CLI scripts | [Source architecture](src/README.md) and [scripts](scripts/README.md) |
| Contribute or report an issue | [Contribution guide](CONTRIBUTING.md) and [GitHub Issues](https://github.com/unb-lamfo-or-ai-hpc/model-agrologistic/issues) |

## Citation and reuse

Cite the [article](https://unb-lamfo-or-ai-hpc.github.io/model-agrologistic/) for the research findings and use [`CITATION.cff`](CITATION.cff) with the exact Git commit or tag for the software. The [data guide](data/README.md) records the historical Zenodo release and the status of the MVP3.0 inventory. Original code is available under the [MIT License](LICENSE). Data, software dependencies and other third-party assets have their own [reuse terms](LICENSING.md).
