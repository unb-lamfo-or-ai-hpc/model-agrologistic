# Agrologistic MVP3.0 · S7-E submission review

This English article and separate supplement use the restored PR #180 sources at `3c3d64c476df3728e14cd90e72ba1ff0ea7e3aa0`. The review branch targets that draft so the diff isolates this editorial work. The historical tables, maps and comparison campaigns remain accessible in the [complete PR #180 edition](https://github.com/unb-lamfo-or-ai-hpc/model-agrologistic/tree/3c3d64c476df3728e14cd90e72ba1ff0ea7e3aa0/manuscript/mvp3-review) and the [PR #157 reference](https://github.com/unb-lamfo-or-ai-hpc/model-agrologistic/pull/157).

## Scope of changes

- The article retains the authorship, title, abstract, keywords, research question and central objective. The specific resource objective now names the chronological work. The related work retains its citations and gains signposting around the review tables.
- The methods use the chronological W model with four penalties, its investment controls, independent validation and computational measurements. The article retains the policy, empirical efficiency, scale and value-of-information results. Each numbered display has a lead and a subsequent paragraph explaining how to read it.
- Appendix A embeds the same original PDF. Appendices B–F retain their roles and place the historical implementation, trial and map material in the archived sources. Appendix G retains the complete active scale, telemetric and value-of-information evidence.
- The two vector maps use the v2 warehouse identifiers and the versioned IBGE boundaries. The h215 map joins the accepted DET and STO vectors to the original registry and distinguishes an opening indicator from an installation. The coverage map shows the site membership changes between h215, h300, h400 and h500. It makes no claim about which sites receive investment at the larger sizes or whether their road arcs are nested.
- The data statement distinguishes the historical public DOI from the reported MVP3.0 draft and the [#181 candidate manifest](https://github.com/unb-lamfo-or-ai-hpc/model-agrologistic/pull/181). Author declarations and the exact journal submission format remain for author review.

## Local compilation

Extract the complete editable package to one directory. It contains `main.tex`, `supplement.tex`, both table fragments, the bibliography, the template files and the artwork that the TeX sources use. Build with current TeX Live.

```text
pdflatex -interaction=nonstopmode -halt-on-error main.tex
bibtex main
pdflatex -interaction=nonstopmode -halt-on-error main.tex
pdflatex -interaction=nonstopmode -halt-on-error main.tex
pdflatex -interaction=nonstopmode -halt-on-error supplement.tex
pdflatex -interaction=nonstopmode -halt-on-error supplement.tex
```

In the repository, the new source files and maps are under `manuscript/s7e-submission/`. The existing figures and bibliography are unchanged. The editable package assembles the exact dependencies into one directory without modifying the publication workflow. Build validation and figure provenance are recorded in the package. Bibliography reconstruction retains the existing BibTeX notice about missing page information for `pera2026`.
