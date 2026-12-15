# MVP3.0 article and separate supplement

The published study is **Computational Scalability of Deterministic and Two-Stage Stochastic MILP Models for Grain-Storage Network Design and Hub Location**.

- [Article and PDF download](https://unb-lamfo-or-ai-hpc.github.io/model-agrologistic/)
- [Separate supplement, Appendices A–G](https://unb-lamfo-or-ai-hpc.github.io/model-agrologistic/supplementary-review.html)
- [Complete editable LaTeX project](https://unb-lamfo-or-ai-hpc.github.io/model-agrologistic/editable-sources.zip)
- [Public manifest with the deployed source revision and SHA-256 values](https://unb-lamfo-or-ai-hpc.github.io/model-agrologistic/publication-manifest.json)

The S7-E submission edition is available from the integrated review commit. See the [article in LaTeX](https://github.com/unb-lamfo-or-ai-hpc/model-agrologistic/blob/e0948c2780d62d6fa6433e010a4b668dfa311201/manuscript/s7e-submission/main.tex), [separate supplement](https://github.com/unb-lamfo-or-ai-hpc/model-agrologistic/blob/e0948c2780d62d6fa6433e010a4b668dfa311201/manuscript/s7e-submission/supplement.tex) and [compilation receipt](https://github.com/unb-lamfo-or-ai-hpc/model-agrologistic/blob/e0948c2780d62d6fa6433e010a4b668dfa311201/manuscript/s7e-submission/s7e-integration-verification-20261215.json). The [public manifest](https://unb-lamfo-or-ai-hpc.github.io/model-agrologistic/publication-manifest.json) identifies the edition currently deployed on GitHub Pages.

The restored [MVP3 review edition](mvp3-review/main.tex) and its [supplement](mvp3-review/supplement.tex) preserve the S6 record. The [preservation receipt](mvp3-review/preservation-receipt.json) traces that edition to the frozen [PR157 sources](author-review/README.md). The [Quarto sources](index.qmd) record the historical editorial representation.

## Reading route

| Appendix | Purpose |
| --- | --- |
| A | Preserved systematic literature review |
| B | Human-supervised research workflow and verification |
| C | Implementations, validation and historical computational evidence |
| D | Data lineage, units, coefficients and construction of the experimental instances |
| E | Historical geographic decisions, maps and flow-distance evidence |
| F | Data access, licensing and historical and candidate publication inventories |
| G | Chronological balances, policy comparisons, scale results and instrumented resources |

Start with the [MVP3.0 evidence guide](../docs/mvp3_evidence.md) to trace claims back to the original scientific records. Appendix G explains how the application clock, solver runtime, Slurm time, declared threads and memory measurements were interpreted.

## Validate or build locally

From the repository root, use Python 3.13 and the [development dependencies](../docs/mvp3_reproduction.md#public-checks-without-a-solver-license). For full PDF compilation, install a TeX distribution with `pdflatex` and the packages specified in the [Pages workflow](../.github/workflows/manuscript-pages.yml).

```shell
python -B scripts/build_author_review.py --check-assets --edition MVP3.0
python -B scripts/build_author_review.py --edition MVP3.0
```

The builder uses the verified LaTeX and asset sources and writes to a fresh `manuscript/_manuscript/` directory. Archive an earlier build elsewhere if that output directory is already occupied. The build runs without optimizers or cluster credentials. The editable ZIP includes the class files, bibliography, artwork, original Appendix A and a checksum inventory.

[Publish reviewed manuscript](https://github.com/unb-lamfo-or-ai-hpc/model-agrologistic/actions/workflows/manuscript-pages.yml) is a manually dispatched GitHub Actions workflow for the reviewed `main` snapshot. Review the source hashes and publication output for the authorized commit. The public manifest identifies the files users receive from the site.
