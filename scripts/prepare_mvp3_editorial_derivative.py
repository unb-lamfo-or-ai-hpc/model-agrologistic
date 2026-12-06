"""Preserve PR157 through Related Work and replace only the authorized suffix."""

from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REVIEW = ROOT / "manuscript/author-review"
TARGET = ROOT / "manuscript/mvp3-review"
PANDOC = Path(r"C:\Program Files\Quarto\bin\tools\pandoc.exe")


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def main():
    if (TARGET / "mvp3-methods.tex").exists():
        raise SystemExit("The full PR157 revision now uses scripts/assemble_mvp3_editorial.py.")
    parser = argparse.ArgumentParser()
    parser.add_argument("--review-pdf", type=Path)
    args = parser.parse_args()
    original = (REVIEW / "main.tex").read_bytes()
    manifest = json.loads((REVIEW / "publication-source.json").read_bytes())
    assert sha(original) == manifest["files"]["main.tex"]
    boundary = b"\\section{Materials and methods}"
    assert original.count(boundary) == 1
    prefix = original.split(boundary)[0]
    TARGET.mkdir(exist_ok=True)
    subprocess.run(
        [
            str(PANDOC),
            "-f",
            "markdown+tex_math_dollars",
            "-t",
            "latex",
            "--wrap=none",
            str(TARGET / "methodology-onward.md"),
            "-o",
            str(TARGET / "methodology-onward.tex"),
        ],
        check=True,
    )
    suffix = original[original.index(b"\\section{Acknowledgements}") :]
    body = (TARGET / "methodology-onward.tex").read_bytes().replace(b"\r\n", b"\n")
    (TARGET / "methodology-onward.tex").write_bytes(body)
    output = prefix + body + b"\n" + suffix
    assert output[: len(prefix)] == prefix
    (TARGET / "main.tex").write_bytes(output)
    receipt = {
        "schema": "pr157-protected-prefix-v1",
        "date": "2026-12-04",
        "original_source_sha256": sha(original),
        "protected_prefix_bytes": len(prefix),
        "protected_prefix_sha256": sha(prefix),
        "derivative_prefix_sha256": sha(output[: len(prefix)]),
        "protected": [
            "title",
            "abstract",
            "Introduction",
            "research question",
            "objectives",
            "Related Work",
        ],
        "first_authorized_change": "Materials and methods",
        "original_pdf_sha256": "f2bae48b4784a3603e76b068fa87e12023ca4054acc1614a4c63051f7b9c3793",
        "original_pdf_pages": 36,
        "originals_overwritten": False,
        "new_pdf_compiled": args.review_pdf is not None,
        "publication_authorized": False,
    }
    if args.review_pdf:
        receipt["local_review_pdf_sha256"] = sha(args.review_pdf.read_bytes())
        receipt["local_review_pdf"] = str(args.review_pdf.resolve())
        receipt["local_review_only"] = True
    (TARGET / "preservation-receipt.json").write_text(
        json.dumps(receipt, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(receipt))


if __name__ == "__main__":
    main()
