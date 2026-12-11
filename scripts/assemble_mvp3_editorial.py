"""Restore the PR157 edition and add the chronological article and supplement material."""

import re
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


def chronologically_focused_edition(article, supplement):
    """Apply the coauthor scope after restoring the historical source."""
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
Resource measurements describe the tested computing configurations.
These results connect attainable solution quality to agricultural decisions
under the represented network, scenarios and costs.
"""
    article = replace_between(
        article, br"\begin{abstract}", br"\end{abstract}", abstract,
    ).replace(b"\n\n\\end{abstract}", b"\n\\end{abstract}", 1)
    article = replace_between(
        article, b"A complementary diagnostic question", b"The general objective",
        rb"""The analysis connects the construction and solution of the MILPs
to the quality and agricultural implications of the independently validated
plans. The chronological design distinguishes the selection of an investment
reference at h215 from the fixed-\(K\) assessment at larger populations.""",
    )
    article = replace_between(
        article, b"The specific objectives seek three distinct contributions.",
        br"Table~\ref{tbl-objectives}",
        rb"""Three contributions support that objective. C1 integrates large-scale
DET and STO implementations with resource instrumentation, independent
validation and traceability. C2 uses the validated plans to interpret
installed capacity, domestic service, exports and physical bottlenecks.
C3 evaluates attainable solution quality across the chronological experiments
and compares admissible plans by cost, service and capacity penalties.
Appendix B documents the human-supervised verification that supports these
three contributions.""",
    )
    article = replace_once(
        article,
        b"as warehouse populations increase; additionally characterize root-relaxation "
        b"effort in an exploratory h300 experiment & C1",
        b"as warehouse populations increase, with results reported by computing "
        b"configuration & C1, C3",
    )
    article = replace_once(
        article,
        b"h400 and h500  & C2",
        b"h400 and h500, and compare the admissible policy menus at h215 & C2, C3",
    )
    article = replace_once(
        article, rb"scientific decision provenance, verification and reproducibility & C3",
        rb"scientific decision provenance, verification and reproducibility & C1, C3",
    )
    article = replace_once(
        article,
        b"This distinction is examined below using recorded solver logs and an explicitly "
        b"exploratory experiment.",
        b"The chronological runs retain root and total optimization times where the logs support "
        b"their reconstruction. Appendix C preserves the earlier controlled root-method evidence.",
    )

    article = replace_between(
        article, b"The study comprises the reference experiments",
        br"The investment formulation follows \citet{rosa2026thesis}",
        rb"""The MVP3.0 study evaluates chronological warehouse-only networks for
soybean and maize. The DET and STO equations below give the reference
formulation. Section~\ref{mvp3-methods} defines the chronological changes
to the objective, calendar and capacity and policy controls. Appendix G
gives the capacity rows, including the added shipping slack.""",
    )
    article = replace_once(
        article, b"S2--S9 are the full\nscenario system",
        b"S2--S9 give the reference\nscenario system",
    )
    article = replace_between(
        article, b"The model records unmet domestic demand, stock above static storage",
        br"\subsection{Data lineage and network",
        rb"""The chronological model records unmet domestic demand and the
excesses of static storage, reception and shipping in four separate
slack variables. The objective adds the associated penalties to
investment, transport and inventory-holding costs. We report the
economic subtotal and each physical quantity separately.

Unmet demand costs BRL 90,000 per tonne. Each capacity exceedance costs
BRL 45,000 per unit, with tonne-periods for static storage and tonnes
for reception and shipping. Appendix C describes the links between
capacity slacks and candidate activation. Appendix D provides the
unit conversions. Section~\ref{mvp3-methods} gives the chronological
objective and the policy constraints.""",
    )
    article = replace_between(
        article, b"\\subsection{Experimental and validation\nprotocol}",
        br"\subsection{Geographic figures}",
        rb"""\subsection{Validation and solution quality}
\label{experimental-and-validation-protocol}

An independent check reconstructs costs and tests the exported decisions in
their original units. It uses an absolute tolerance of \(10^{-5}\) and a
relative tolerance of \(10^{-8}\) scaled to the quantities compared.
For minimization, the common relative gap is \((z-b)/|z|\) for finite
nonzero incumbent objective \(z\) and finite lower bound \(b\le z\).
The gap is zero if both values are zero. Other zero incumbents, missing
or nonfinite values, and inconsistent bounds leave the gap unavailable.
The gap measures the quality of the penalized objective. Appendix G
records both trajectory and terminal evidence for the chronological runs.

Appendix C provides the implementation lineage and preserves the reference
protocols for earlier topology, solver and thread comparisons.""",
    )
    article = replace_between(
        article, b"The maps display facility positions", br"\subsection{Human-supervised",
        rb"""Facility maps use IBGE boundaries, and flow distances come from
the versioned OSRM network. Appendix E preserves the historical maps of
investment and flow and identifies the cases they depict. The chronological
investment counts and grain balances reported here are linked to the
corresponding registry and case hashes in Appendix G.""",
    )
    historical_results = article[
        article.index(b"We first report the original computational") :
        article.index(br"\subsection{Chronological h215 experiments}")
    ]
    figures = re.findall(rb"\\begin\{figure\}(?:(?!\\end\{figure\}).)*\\end\{figure\}%?",
                         historical_results, flags=re.DOTALL)
    preserved_figures = [
        item for item in figures
        if b"{scalar_threads.pdf}" in item or b"{h300_root_final.pdf}" in item
    ]
    if len(preserved_figures) != 2:
        raise ValueError("Expected the two original historical computing figures")
    article = replace_between(
        article, b"We first report the original computational",
        br"\subsection{Chronological h215 experiments}",
        rb"""The results follow the evidence used to assess the research question.
We first trace the investment reference and policy effects at h215, then
report computational resources and quality, and finally examine the
three validated STO populations at fixed \(K=4\).
The earlier topology and solver studies retain their original configurations
in the \href{"""
        rb"https://github.com/unb-lamfo-or-ai-hpc/model-agrologistic/blob/"
        rb"2f2b269376a0044fb2299797416dc42044cde799/manuscript/author-review/main.tex"
        rb"""}{PR157 reference article}
and in Appendices C and E.""",
    )
    article = replace_between(
        article, b"The computational interpretation below follows",
        br"\subsection{What the chronological experiments explain}",
        rb"""The chronological campaign relates three aspects of the same planning
problem. The implementation determines which decisions can be computed and
validated. The agricultural accounts describe the resulting investment
and grain flows. The experimental comparisons document how quality and
resource use change within the tested designs.""",
    )
    article = replace_between(
        article, b"Eleven validated native Gurobi observations",
        b"The chronological extension establishes",
        rb"""The chronological experiments connect the attainable quality of large
DET and STO models to the investment and operating plans they produce.
The model grows with the warehouse population and the operating detail
carried for each scenario. The instrumented AMD series shows increasing
native optimization time and job memory, with a substantial root-relaxation
share at h500. The reported gaps and independent reconstruction establish
the quality and physical validity of the returned plans under their
respective experimental settings.""",
    )
    article = replace_once(
        article, b"The chronological extension establishes two complementary results at h215.",
        b"The h215 experiments establish two complementary results.",
    )
    article = replace_between(
        article, b"Future studies should assess the repeatability",
        br"\section{Reproducibility and",
        rb"""Controlled repetitions on matched hardware could separate the effects
of population, memory and solver effort. A formulation study could examine
alternatives to the extensive form and report both time to quality and the
resources needed to reach it. A separate agricultural validation could
calibrate investment costs, handling coefficients, emergency penalties,
site suitability and service requirements before applying the model to a
specific planning decision.""",
    )
    article = replace_once(
        article,
        b"TeX} are generated from the Quarto sources. Their figures, bibliography,",
        b"TeX} are the reviewed editorial sources. Their figures, bibliography,",
    )
    article = replace_between(
        article, b"The research dataset is publicly available in Zenodo",
        br"\section{Acknowledgements}",
        rb"""The versioned MVP3.0 inventory lists eleven derived files that support
the chronological results. They cover grain balances, costs and capacity
penalties, admissible policy comparisons, certified reuses, and the scale
and resource records. The
\href{"""
        rb"https://github.com/unb-lamfo-or-ai-hpc/model-agrologistic/blob/"
        rb"2f2b269376a0044fb2299797416dc42044cde799/"
        rb"data/manifests/mvp3_zenodo_candidate_20261207.json"
        rb"""}{MVP3.0 inventory}
identifies the source, checksum and access conditions of each file.
The MVP3.0 Zenodo deposit is pending. Appendix F documents the relationship
between the new inventory and the historical input record.

Appendices D and E identify the inputs, geographic records and
decision companions. OpenStreetMap derivatives retain ODbL terms, and
the project code is released under the MIT licence. File-level
redistribution conditions are recorded in the dataset inventories.""",
    )

    supplement = replace_once(supplement, br"\date{2026-11-18}", br"\date{2026-12-07}")
    supplement = replace_once(supplement, "PAREI A ANÁLISE AQUI\n\n".encode(), b"")
    appendix_d = b"\\section{Appendix D Data and Preparation"
    supplement = section_before(
        supplement, appendix_d,
        rb"""\subsection{Historical computational exhibits from PR157}

The following figures retain the original thread and root-method observations
from the historical warehouse-only design. Their original settings and
outcomes are documented in this appendix. The chronological protocol and its
resource records appear in \hyperref[appendix-mvp3]{Appendix G}.

""" + b"\n\n".join(preserved_figures) + b"\n\n\\clearpage",
    )
    supplement = replace_once(
        supplement, b"\\section{Appendix B Human-supervised AI-assisted\n"
        br"research}\label{appendix-b-human-supervised-ai-assisted-research}",
        br"""\section{Appendix B Human-supervised AI-assisted
research}\label{appendix-b-human-supervised-ai-assisted-research}

For the MVP3.0 campaign, independent validation traces the accepted plans to
the executed sources and normalized inputs. The case identities, physical
checks and resource evidence are linked in
\hyperref[appendix-mvp3]{Appendix G}.""",
    )
    supplement = replace_once(
        supplement,
        b"For the chronological cases, the normalized-v2 inputs and case hashes ",
        b"The chronological case records identify the effective v2 coefficients and "
        b"the 60 months sorted from January 2021 to December 2025. "
        b"For these cases, the normalized-v2 inputs and case hashes ",
    )
    supplement = replace_between(
        supplement, b"The scalar objective uses three artificial coefficients",
        b"These weights allow the optimizer",
        rb"""The chronological objective charges BRL 90,000 per tonne of unmet
domestic demand and BRL 45,000 per unit of each capacity exceedance.
Static exceedance is reported in tonne-periods. Reception and shipping
exceedances are already period flows in tonnes, so their aggregation
requires no further multiplication by operating days.
The earlier scalar objective retained in Appendix C has no shipping term.""",
    )
    supplement = replace_once(
        supplement,
        b"The PR157 maps in this appendix locate investments in the accepted "
        b"historical\nplanning solutions.",
        rb"""The PR157 maps in this appendix locate investments in the accepted historical
planning solutions. The corresponding historical cohorts are identified in
each group of figures. Chronological MVP3.0 investment and location records
are linked from \hyperref[appendix-mvp3]{Appendix G}.""",
    )
    supplement = replace_between(
        supplement,
        br"\subsection{F2. National investment",
        br"\subsection{F3. Full-resolution",
        rb"""\subsection{F2. Derived MVP3.0 results}\label{f2.-national-investment-summaries}

The candidate inventory for a separate MVP3.0 Zenodo deposit comprises eleven
files derived from the chronological campaign. It covers the h215 balances
and decisions, policy contrasts and admissibility, verified reuse, the
large-population assessment, and resource telemetry. Each file has a stated
scope, source, access status and checksum in the
\href{"""
        rb"https://github.com/unb-lamfo-or-ai-hpc/model-agrologistic/blob/"
        rb"2f2b269376a0044fb2299797416dc42044cde799/"
        rb"data/manifests/mvp3_zenodo_candidate_20261207.json"
        rb"""}{versioned MVP3.0 inventory}.
The deposit is pending. The v0.2.0 DOI in F1 identifies the historical input
record. The original historical investment summaries and their provenance
remain available with the PR157 sources.""",
    )
    supplement = replace_once(
        supplement,
        b"The\nnational investment summaries support verification of those totals.",
        b"The\nversioned manifests identify which derived totals can be verified "
        b"from the exported records.",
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
    main_tex, supplement = chronologically_focused_edition(main_tex, supplement)
    (REVIEW / "main.tex").write_bytes(main_tex)
    (REVIEW / "supplement.tex").write_bytes(supplement)


if __name__ == "__main__":
    main()
