# Contributing to Model Agrologistic

Use [GitHub Issues](https://github.com/unb-lamfo-or-ai-hpc/model-agrologistic/issues) to report a problem or propose an improvement. Include the Git revision, environment and a minimal example. For scientific issues, identify the case, data lineage, population, topology, mode and policy. Use public fixtures or sanitized evidence in public issues.

## Set up a development environment

Use Python 3.13 and the [reproduction guide](docs/mvp3_reproduction.md) to install the development dependencies and run a public check. For changes to implementation or packaging, use the applicable [test guidance](tests/README.md) and run lint.

```shell
python -m ruff check .
python -m pytest -q tests/test_mvp3_chronology.py tests/test_mvp3_s1i_refusal.py
```

The project uses English for current documentation, code comments and docstrings. Preserve stable workbook fields, geographic identifiers, localization keys, units and mathematical terminology.

## Preserve experiment lineage

- Scientific claims should identify the exact source, input, configuration, solver outcome and independent validation. Keep previous attempts and their artifacts.
- A comment or docstring changes any source hash that covers the file. For effective model changes, preserve the original source identities and compare executable behavior before classifying a change as documentary. Reproduction of a sealed historical package uses its own checkout and tools.
- Keep new scientific executions under operator control. Document new resource conditions, software versions and license requirements in their case records.
- Use the [data guide](data/README.md) and [licensing boundaries](LICENSING.md) before attaching data, logs or model outputs.

## Submit a pull request

Target `develop`. Explain the purpose, affected files or contracts, verification performed and any limitations. For documentation changes, check relative links and verify shell examples against the actual entry points. Keep an incomplete revision in draft. Use the repository's required checks and wait for maintainer authorization before merging.

The promotion and manual GitHub Pages workflow apply to reviewed manuscript snapshots. See [manuscript publication](manuscript/README.md) for the canonical LaTeX source and public download manifest.
