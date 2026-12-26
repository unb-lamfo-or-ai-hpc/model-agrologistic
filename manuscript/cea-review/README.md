# Agrologistic CEA coauthor review

This LaTeX edition contains the article and its separate supplement.
The scope is the native Gurobi 14 study. The h600/STO/P0/K1 comparison
uses the independently validated v4 incumbent from job 2346064.
The supplement records the earlier accepted v2 incumbent and the
failed v3 start import. The embedded Appendix A is the original PDF.

Compile the documents from this directory with TeX Live or an
equivalent LaTeX installation that provides the packages loaded by
the sources.

    latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex supplement.tex

The h600 comparison links the table, map and telemetry through
`h600-v4-evidence.json` and `scale-figure-data.json`. These files carry
derived results. The terminal archive is retained under its recorded
SHA-256. The Zenodo addendum records the candidate scope.

To regenerate the two updated figures from the aggregate data, use
Python with ReportLab, pyproj and Shapely, and provide the repository's
IBGE geometry file.

    python rebuild_scale_figures.py ../../data/cartography/ibge_2023_simplified.json.gz

The draft supports author and coauthor review. Publication approval is
recorded separately.
