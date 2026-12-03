# Editorial derivative of the approved PR157 article

This Draft belongs to PR169. It does not replace the frozen author-review
edition, approved PDF, historical datasets, original Appendix A or publication
source. No new article PDF has been compiled or published.

`main.tex` retains the first32,417bytes of the approved source exactly: title,
abstract, Introduction, research question, objectives and Related Work.
`preservation-receipt.json` binds this prefix to its SHA256 and the original
36-page PDF. The first authorized change is Materials and methods.

`methodology-onward.md` is the editable English extension; the corresponding
TeX is generated with Pandoc by `scripts/prepare_mvp3_editorial_derivative.py`.
That script checks the frozen original hash and refuses a changed prefix.
For subsequent PDF compilation, materialize the reviewed template dependencies
from `../author-review/publication-assets.zip` into a separate build directory
and use the unchanged bibliography `../author-review/references.bib`. Preserve
the asset archive and frozen sources. The current source has no unresolved
internal reference labels; this is not a claim of PDF layout validation.

The original abstract remains intentionally frozen under the author's mandate.
Its computational claims refer to the separate historical MVP2 cohort. The new
Methods/Results distinguish that cohort from chronological MVP3/h215; no older
result is silently relabelled as a corrected MVP3 run. Full spatial/monthly
A1-A5 synthesis, robust coordinate intervals and exact product-level synthesis
remain editorial work, rather than fabricated results.

The 16-row collected menu is in
`docs/evidence/mvp3_observed_frontier_20261203.csv` and its JSON companion.
Coordinate screening is descriptive and conditional on mode, K and policy
admissibility; it is not a global Pareto certificate. Native Z bounds do not
certify economic cost as a separate objective. No new optimization is required
to collect the accepted summaries or recover an already existing remote file.
