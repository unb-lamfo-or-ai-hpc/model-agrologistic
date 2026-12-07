# PR157-based article and separate supplement for coauthor review

The 5 December revision restores the full PR157 article and Appendices A–F.
The source for each document is the corresponding frozen LaTeX file in
`manuscript/author-review`. The approved article supplies the unchanged
32,417-byte prefix through Related Work. Original paragraphs, equations,
tables, figures, maps, bibliography and declarations remain in the revised
article, with explicit historical context in the relevant sections.

The chronological MVP3 material enters from Materials and methods onwards.
Its observed data cover h215. The article reserves h300, h400 and h500
results, with detailed registers in Appendix G. The supplement includes the
frozen Appendix A PDF and retains the other original appendices. Appendix G
provides the new equations, agricultural balances, policy screens and
computational timings. All appendices are in the separate supplement.

`mvp3-methods.tex`, `mvp3-results.tex`, `mvp3-discussion.tex` and
`mvp3-supplement.tex` are the authored additions.
`scripts/render_mvp3_resource_tables.py` renders the resource tables.
`scripts/assemble_mvp3_editorial.py` checks the frozen source hashes and
assembles the two LaTeX documents. `scripts/plot_mvp3_editorial.py` renders
vector figures using Seaborn and Matplotlib and the versioned A1–A5 tables.
The source package contains the reviewed artwork and build dependencies.

The 4 December compact derivative is historical. Its editable
`methodology-onward.md` and generated `methodology-onward.tex` are retained
for traceability. Use the assembler above for this edition.

Pending coauthor review concerns the interpretation and selection of
contrasts for the larger-population campaign. Review PDFs are local
working documents and the Pages candidate remains unapproved.
