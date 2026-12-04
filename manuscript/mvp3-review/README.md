# Editorial derivative of the approved PR157 article

This Draft belongs to PR169. It does not replace the frozen author-review
edition, approved PDF, historical datasets, original Appendix A or publication
source. A local 18-page EN review PDF was compiled on 4 December 2026;
it is not a publication or an approved replacement of the PR157 edition.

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
the asset archive and frozen sources. The working PDF was rendered with
Poppler and inspected page by page. An inherited BibTeX warning about the
empty pages field in pera2026 was retained; the frozen bibliography was not changed.

The original abstract remains intentionally frozen under the author's mandate.
Its computational claims refer to the separate historical MVP2 cohort. The new
Methods/Results distinguish that cohort from chronological MVP3/h215; no older
result is silently relabelled as a corrected MVP3 run. Monthly/warehouse A1-A5
accounts, coordinate intervals and product/scenario service are complete.
The 4 December cross-review distinguishes 69 opening flags from 65 physically
installed candidates in DET/P0/K4; the other 15 vectors install 69 candidates.
Four zero-capacity opening flags have no activity. No new solve was needed.

The 16-row collected menu is in
`docs/evidence/mvp3_observed_frontier_20261203.csv` and its JSON companion.
Coordinate screening is descriptive and conditional on mode, K and policy
admissibility; it is not a global Pareto certificate. Native Z bounds do not
certify economic cost as a separate objective. No new optimization is required
to collect the accepted summaries or recover an already existing remote file.

The conservation bound for final stock is verified in 40 alpha product/scenario
rows. With no disposal, mandatory routing of supply and free terminal stock,
soybean alone requires 99.673822 million tonnes of final inventory under alpha50
in DET and the same expected bound in STO. This is an accounting explanation,
not a reserve recommendation or a stochastic-value estimate.

The working manuscript is ready for coauthor review. Title, abstract, Introduction,
question, objectives and Related Work remain protected. Any later request to
revise those sections requires the researcher's express scope change. The author's
4 December mandate permits preparing PR169 as Ready for review after its checks.
Coauthor scientific approval is pending; merge, publication and additional
scientific runs remain unauthorized.
