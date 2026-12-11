"""Restore the PR157 edition and add the chronological article and supplement material."""

from hashlib import sha256
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FROZEN = ROOT / "manuscript/author-review"
REVIEW = ROOT / "manuscript/mvp3-review"

APPROVED_PREFIX_EDITS = (
    (b"millions of strategic decisions", b"millions of decision variables"),
    (b"a open-source solver", b"an open-source solver"),
    (b"the larger 500-facility instance reaches", b"the historical 500-facility run reached"),
    (b"How computational scalability affects", b"How does computational scalability affect"),
    (b"HPC infrastruture to", b"HPC infrastructure to"),
    (b"HPC infrastruture.", b"HPC infrastructure."),
    (br"Complementarily, \citet{garima2024}", br"In addition, \citet{garima2024}"),
)


def read(folder, name):
    return (folder / name).read_bytes()


def section_before(source, key, content):
    if source.count(key) != 1:
        raise ValueError(f"Expected unique insertion anchor {key!r}")
    return source.replace(key, content.strip() + b"\n\n" + key)


def replace_once(source, before, after):
    if source.count(before) != 1:
        raise ValueError(f"Expected unique replacement anchor {before!r}")
    return source.replace(before, after)


def approved_article_prefix(prefix):
    if len(prefix) != 32417:
        raise ValueError("Unexpected PR157 protected prefix size")
    for before, after in APPROVED_PREFIX_EDITS:
        prefix = replace_once(prefix, before, after)
    return prefix


def replace_between(source, opening, closing, content):
    start = source.index(opening)
    end = source.index(closing, start + len(opening))
    return source[:start] + content.strip() + b"\n\n" + source[end:]


def integrate_full_edition(article, supplement):
    """Integrate the chronology and coauthor updates into the complete edition."""
    abstract = rb"""
\begin{abstract}
Grain-storage network design links long-term investments to monthly decisions
on receipts, inventory, shipments and deliveries. We assess the computational
scalability and agricultural implications of deterministic and two-stage
stochastic mixed-integer linear programs for Brazilian soybean and maize.
The models use 60 chronological months, with nine supply and demand scenarios
in the stochastic formulation. We independently validate returned plans,
separate economic costs from emergency penalties, and record computational
effort by phase and attained objective gap.

At 215 warehouses, both formulations first satisfy the neutral reference
criterion at investment factor $K=4$, with full domestic service and four
shortage and capacity measures within tolerance. Domestic service floors of
90\% and 95\% are feasible at $K=1$ when penalized emergency capacity is
allowed. An export ceiling of 50\% retains approximately 99.674 million
tonnes of soybean at the end of the horizon in both formulations. The
modeled balance carries that stock forward as exports are constrained.
We compare
cost, service and capacity penalties within admissible policy menus.
At fixed $K=4$, the three larger stochastic cases serve all domestic demand
in every scenario and install capacity at 138, 206 and 251 candidate sites,
respectively. From 300 to 500 sites, observed economic cost falls by
BRL 10.19 billion, predominantly through lower transport costs.
At h215/P0/K4, the penalized-objective intervals for VSS and EVPI
are BRL 62.022--62.037 and 3.328--3.364 billion, respectively.
Resource measurements describe the tested computing configurations.
These results connect attainable solution quality to agricultural decisions
under the represented network, scenarios and costs.
"""
    article = replace_between(
        article, br"\begin{abstract}", br"\end{abstract}", abstract,
    ).replace(b"\n\n\\end{abstract}", b"\n\\end{abstract}", 1)
    # Preserve the PR157 narrative and all floats. Put the MVP3 updates at
    # named transitions so readers can identify the cohort for each result.
    article = section_before(
        article, b"The general objective",
        rb"""The chronological experiments complement that diagnostic by connecting
attainable solution quality to the investment and operating outcomes of
the independently validated plans. The study selects an investment
reference at h215 and evaluates larger populations at that fixed level.""",
    )
    article = section_before(
        article, br"Table~\ref{tbl-objectives} links",
        rb"""The chronological extension develops these contributions through
resource instrumentation and physical validation, analysis of service and
capacity, and comparisons of cost, service and capacity penalties within
admissible policy menus.""",
    )
    article = replace_once(
        article, b"as warehouse populations increase; additionally characterize root-relaxation "
        b"effort in an exploratory h300 experiment & C1",
        b"as warehouse populations increase, reporting each computing configuration "
        b"and retaining the historical h300 root-relaxation experiment & C1",
    )
    article = replace_once(
        article, b"h400 and h500  & C2",
        b"h400 and h500, with admissible policy comparisons at h215 & C2",
    )
    article = replace_once(
        article, b"The study comprises the reference experiments reported in PR157 "
        b"and a chronological policy extension.",
        b"The study comprises the historical reference experiments reported in PR157 "
        b"and the chronological MVP3.0 experiments for warehouse-only soybean and maize networks.",
    )
    article = replace_once(
        article, b"S2--S9 are the full\nscenario system",
        b"S2--S9 give the historical reference\nscenario system",
    )
    article = replace_once(
        article, b"The model records unmet domestic demand, stock above static storage",
        b"The historical reference model records unmet domestic demand, stock above static storage",
    )
    article = section_before(
        article, br"\subsection{Data lineage and network",
        rb"""The chronological model adds a separate shipping slack and retains
separate unmet demand, static storage and reception slacks. The analysis
reports the economic subtotal and each physical quantity. In the P0
objective unmet demand costs BRL 90,000 per tonne, with BRL 45,000 per
tonne-period of static storage exceedance and per tonne of reception or
shipping exceedance. Section~\ref{mvp3-methods} gives the chronological
formulation, with the capacity rows reproduced in Appendix G.""",
    )
    article = section_before(
        article, br"\subsection{Geographic figures}",
        rb"""\paragraph{Chronological validation and solution quality.}
The independent check uses absolute tolerance \(10^{-5}\) and relative
tolerance \(10^{-8}\) scaled to the compared quantities. For minimization,
the relative gap is \((z-b)/|z|\) for finite nonzero incumbent \(z\) and
finite lower bound \(b\leq z\). The gap is zero for \(z=b=0\). Other zero
incumbents and invalid bounds leave the gap unavailable. Appendix G
retains the progress and terminal evidence of the chronological runs.""",
    )
    article = section_before(
        article, br"\subsection{Human-supervised",
        rb"""The maps retained in the article and Appendix E depict the identified
historical solutions. Appendix G links the chronological balances and
investment counts to their own registry and case identities.""",
    )
    article = section_before(
        article, b"Eleven validated native Gurobi observations",
        br"\subsection{Historical reference findings}",
    )
    article = section_before(
        article, b"The chronological extension establishes",
        rb"""\subsection{Chronological MVP3.0 findings}

The chronological experiments connect the achievable quality of large
DET and STO models to the investment and operating decisions they produce.
The instrumented AMD series shows increasing optimization time and job
memory, with a substantial root-relaxation share at h500. The reported
gaps and independent reconstruction establish the quality and physical
validity of the returned plans under their experimental settings.""",
    )
    article = section_before(
        article, br"\section{Reproducibility and",
        rb"""For the chronological study, controlled repetitions on matched
hardware could isolate population and solver effects. A separate
agricultural validation could calibrate investment costs, handling
coefficients, emergency penalties and site suitability before applying
the model to a specific planning decision.""",
    )
    article = replace_once(
        article, b"TeX} are generated from the Quarto sources. Their figures, bibliography,",
        b"TeX} are the reviewed editorial sources. Their figures, bibliography,",
    )
    article = replace_once(
        article, b"The research dataset is publicly available in Zenodo, version 0.2.0",
        b"The historical PR157 input dataset is publicly available in Zenodo, version 0.2.0",
    )
    article = section_before(
        article, br"\section{Acknowledgements}",
        rb"""The versioned chronological MVP3.0 inventory identifies eleven derived
files supporting the balances, policy comparisons, certified reuses,
scale assessment and resource measurements. The
"""
        rb"\href{https://github.com/unb-lamfo-or-ai-hpc/model-agrologistic/blob/"
        rb"2f2b269376a0044fb2299797416dc42044cde799/data/manifests/"
        rb"mvp3_zenodo_candidate_20261207.json}{MVP3.0 inventory}"
        rb"""
records the source, checksum and access conditions. Its Zenodo deposit
is pending. The S6 extension provides a separate
\href{https://github.com/unb-lamfo-or-ai-hpc/model-agrologistic/pull/180}{versioned analysis record}
for the value-of-information bounds and telemetry.""",
    )

    # Appendices A--F stay in their original order. Add distinctions around
    # the historical settings while retaining all original figures and tables.
    supplement = replace_once(supplement, br"\date{2026-11-18}", br"\date{2026-12-11}")
    supplement = replace_once(supplement, "PAREI A ANÁLISE AQUI\n\n".encode(), b"")
    supplement = replace_once(
        supplement,
        b"The scalar objective uses three artificial coefficients",
        b"The historical scalar objective uses three artificial coefficients",
    )
    supplement = section_before(
        supplement, br"\subsection{D4 Warehouse populations}",
        rb"""\paragraph{Chronological P0 objective.}
The chronological experiment records four penalty quantities. Unmet
domestic demand costs BRL 90,000 per tonne, and capacity exceedance costs
BRL 45,000 per tonne-period of static storage or per tonne of reception or
shipping. The flow exceedances are already period totals in tonnes.
Appendix~\hyperref[appendix-mvp3]{G} gives the chronological equations.""",
    )
    supplement = section_before(
        supplement, br"\subsection{F3. Full-resolution",
        rb"""\paragraph{Chronological MVP3.0 research data.}
The candidate inventory for a separate MVP3.0 Zenodo deposit comprises
eleven derived files for the h215 balances, policy comparisons, certified
reuse, scale campaign and resource telemetry. The
"""
        rb"\href{https://github.com/unb-lamfo-or-ai-hpc/model-agrologistic/blob/"
        rb"2f2b269376a0044fb2299797416dc42044cde799/data/manifests/"
        rb"mvp3_zenodo_candidate_20261207.json}{versioned MVP3.0 inventory}"
        rb"""
records their source, scope, checksum and access status. The deposit is
pending. The v0.2.0 DOI in F1 identifies the historical inputs. The
value-of-information study tables accompany the S6 workflow in PR180.""",
    )
    return article, supplement


def main():
    original = read(FROZEN, "main.tex")
    supplement = read(FROZEN, "supplement.tex")
    anchors = {
        "main": "c80c04f711ff83a4bb3f757b76cfff1188a772a2df0535674d4036084c52d768",
        "supplement": "4727fcb42c8fcf0196c73699a0266d2d8a2f13651044d3136d38cb41b45d8b61",
    }
    for doc, data in (("main", original), ("supplement", supplement)):
        if sha256(data).hexdigest() != anchors[doc]:
            raise ValueError(f"Frozen PR157 {doc} source changed")

    methods = b"\\section{Materials and methods}\\label{materials-and-methods}"
    result = b"\\section{Results}\\label{results}"
    discussion = b"\\section{Discussion}\\label{discussion}"
    final = b"\\section{Final considerations, limitations and future"
    future = b"\\subsection{Future work}\\label{future-work}"
    prefix, body = original.split(methods, 1)
    approved_prefix = approved_article_prefix(prefix)
    main_tex = approved_prefix + methods + body
    introductions = {
        methods: (
            "The study comprises the reference experiments reported in PR157 and a "
            "chronological policy extension. The reference formulation and its "
            "computational protocol follow first. Section~\\ref{mvp3-methods} defines "
            "the chronological experiment and its distinct capacity and policy controls."
        ),
        result: (
            "We first report the original computational and geographic observations "
            "with their recorded inputs and settings. Sections~\\ref{mvp3-h215} and "
            "\\ref{mvp3-scale-results} then present the chronological h215 results "
            "and the completed assessment of larger populations."
        ),
        discussion: (
            "The computational interpretation below follows the reference experiments. "
            "The chronological experiments then clarify how policy and capacity shape "
            "the resulting agricultural plans."
        ),
    }
    for anchor, prose in introductions.items():
        assert main_tex.count(anchor) == 1
        main_tex = main_tex.replace(anchor, anchor + b"\n\n" + prose.encode("ascii"))
    clarifications = {
        b"requirements of repetitions and h500 open.": (
            b"requirements of repetitions and h500 open within that historical campaign."
        ),
        b"and evaluate service, export and capacity scenarios against": (
            b"and evaluate additional service, export and capacity scenarios against"
        ),
        b"Repeat the h400 thread grid under comparable conditions to quantify": (
            b"Repeat the historical h400 thread grid under comparable conditions to quantify"
        ),
        b"Progression to h500\ndepends on a separate resource qualification.": (
            b"Extending that thread grid to h500\ndepends on a separate resource qualification."
        ),
    }
    for before, after in clarifications.items():
        assert main_tex.count(before) == 1
        main_tex = main_tex.replace(before, after)
    for anchor, name in (
        (result, "mvp3-methods.tex"),
        (discussion, "mvp3-results.tex"),
        (final, "mvp3-discussion.tex"),
    ):
        main_tex = section_before(main_tex, anchor, read(REVIEW, name))
    main_tex = section_before(
        main_tex,
        future,
        rb"""
The chronological extension establishes two complementary results at h215.
Both neutral references first satisfy the four-component criterion at
$K=4$. The 90\% and 95\% domestic-service floors are feasible at $K=1$
with penalized excesses. The stock accounts explain how tighter export
ceilings retain grain, and the interval comparison identifies observed
dominated plans within explicitly admissible policy menus. These findings
apply to the represented scenarios, calendar, sites and prices.
""",
    )
    main_tex = section_before(
        main_tex,
        future,
        rb"""
The neutral chronological STO plans for h300, h400 and h500 satisfy the
physical reference criterion at $K=4$ in all nine scenarios. The common
AMD series documents the economic and computational trade-offs of larger
candidate sets. The Intel h215 run provides a separately characterized
reference. Section~\ref{mvp3-scale-results} and Appendix G give the
validated outcomes and measurement conditions.

At h215/P0/K4, the value-of-information analysis shows how planning
across scenarios reduces dependence on emergency storage while meeting
domestic demand in every trajectory. Section~\ref{mvp3-voi-results}
reports the gain over the selected EV investment and the additional
value of perfect information within the experimental objective.
""",
    )
    main_tex = replace_once(
        main_tex,
        b"availability}\\label{reproducibility-and-availability}",
        rb"""availability}\label{reproducibility-and-availability}

The accompanying separate supplement retains Appendices A--F from PR157
and adds Appendix G with the chronological equations, agricultural accounts,
policy screens and run records. The A1--A5 tables identify the original
validated vectors and contain the numerical envelopes behind the figures.
The retained workbook, registry, routing and solver records identify the
scope of the executable experiments.""",
    )
    main_tex = replace_once(
        main_tex,
        rb"""The article and supplementary material are written in Quarto\footnote{\url{https://quarto.org/}}
and can be rendered without an optimizer or HPC credentials.""",
        rb"""The PR157 materials were prepared in Quarto\footnote{\url{https://quarto.org/}}.
This reviewed edition includes editable LaTeX sources and can be rendered without
an optimizer or HPC credentials.""",
    )
    # BibTeX appends the extension in this build. Retain the same bibliography.
    main_tex = main_tex.replace(br"\bibliography{references.bib}", br"\bibliography{references}")
    assert main_tex.split(methods, 1)[0] == approved_prefix
    assert b"\\appendix" not in main_tex and b"\\includepdf" not in main_tex

    appendix_edits = (
        (
            b"through mathematical review and computational verification.",
            b"through mathematical review and computational verification. "
            br"\hyperref[appendix-mvp3]{Appendix G} traces that evidence "
            b"in the chronological campaign.",
        ),
        (
            b"The original gate in C8.2 used a sampled worker-tree peak ceiling of",
            b"In the historical thread grid, the original gate in C8.2 used a sampled "
            b"worker-tree peak ceiling of",
        ),
        (
            b"The h215 reference population contains 146 existing facilities and 69",
            b"For the chronological cases, the normalized-v2 inputs and case hashes "
            br"are indexed in \hyperref[appendix-mvp3]{Appendix G}. "
            b"The h215 reference population contains 146 existing facilities and 69",
        ),
        (
            b"The maps in this appendix locate the investments in each accepted\n"
            b"planning solution.",
            b"The PR157 maps in this appendix locate investments in the accepted historical\n"
            b"planning solutions.",
        ),
        (
            b"The v0.2.0 DOI identifies the historical inputs. The",
            b"The v0.2.0 DOI identifies the historical inputs. "
            b"A future MVP3.0 deposit will have its own reviewed inventory. The",
        ),
    )
    for before, after in appendix_edits:
        supplement = replace_once(supplement, before, after)
    supplement = section_before(supplement, b"\\end{document}", read(REVIEW, "mvp3-supplement.tex"))
    main_tex, supplement = integrate_full_edition(main_tex, supplement)
    (REVIEW / "main.tex").write_bytes(main_tex)
    (REVIEW / "supplement.tex").write_bytes(supplement)


if __name__ == "__main__":
    main()
