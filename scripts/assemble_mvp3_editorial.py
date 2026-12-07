"""Restore the PR157 edition and add the chronological article and supplement material."""

from hashlib import sha256
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FROZEN = ROOT / "manuscript/author-review"
REVIEW = ROOT / "manuscript/mvp3-review"


def read(folder, name):
    return (folder / name).read_bytes()


def section_before(source, key, content):
    if source.count(key) != 1:
        raise ValueError(f"Expected unique insertion anchor {key!r}")
    return source.replace(key, content.strip() + b"\n\n" + key)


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
    reproducibility = b"\\section{Reproducibility and"
    main_tex = original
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
        reproducibility,
        rb"""
The neutral chronological STO plans for h300, h400 and h500 satisfy the
physical reference criterion at $K=4$ in all nine scenarios. The common
AMD series documents the economic and computational trade-offs of larger
candidate sets. The Intel h215 run provides a separately characterized
reference. Section~\ref{mvp3-scale-results} and Appendix G give the
validated outcomes and measurement conditions.
""",
    )
    main_tex = main_tex.replace(
        b"availability}\\label{reproducibility-and-availability}",
        rb"""availability}\label{reproducibility-and-availability}

The accompanying separate supplement retains Appendices A--F from PR157
and adds Appendix G with the chronological equations, agricultural accounts,
policy screens and run records. The A1--A5 tables identify the original
validated vectors and contain the numerical envelopes behind the figures.
The retained workbook, registry, routing and solver records identify the
scope of the executable experiments.""",
    )
    prefix = original.split(methods)[0]
    # BibTeX appends the extension in this build. Retain the same bibliography.
    main_tex = main_tex.replace(br"\bibliography{references.bib}", br"\bibliography{references}")
    assert len(prefix) == 32417 and main_tex.startswith(prefix)
    assert b"\\appendix" not in main_tex and b"\\includepdf" not in main_tex

    supplement = section_before(supplement, b"\\end{document}", read(REVIEW, "mvp3-supplement.tex"))
    (REVIEW / "main.tex").write_bytes(main_tex)
    (REVIEW / "supplement.tex").write_bytes(supplement)


if __name__ == "__main__":
    main()
