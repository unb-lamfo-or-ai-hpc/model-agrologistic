"""Verify the saved workbook independently and export its checked tables."""

import argparse
import csv
import io
import json
from hashlib import file_digest
from math import isclose
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

from audit_mvp3_outputs import must, read_json
from openpyxl import load_workbook


def check_cell(expected, actual, address):
    if isinstance(expected, (float, int)):
        must(
            isinstance(actual, (float, int))
            and isclose(expected, actual, abs_tol=1e-12, rel_tol=1e-13),
            address,
        )
    else:
        must(expected == actual or (expected is None and actual == ""), address)


def verify(path, tables, audit):
    with ZipFile(path) as package:
        must(package.testzip() is None, "Workbook container integrity")
        must(
            sum(
                name.startswith("xl/tables/table") and name.endswith(".xml")
                for name in package.namelist()
            )
            == len(tables) - 2,
            "Missing Excel filters",
        )
    expected = load_workbook(path, read_only=True, data_only=False)
    cached = load_workbook(path, read_only=True, data_only=True)
    must(expected.sheetnames == list(tables), "Workbook sheet names or order")
    formula_count, data = 0, {}
    for name, spec in tables.items():
        ws, cw = expected[name], cached[name]
        cols, nrows = len(spec["headings"]), len(spec["rows"])
        must(
            list(
                next(
                    ws.iter_rows(
                        min_row=6, max_row=6, min_col=2, max_col=cols + 1, values_only=True
                    )
                )
            )
            == spec["headings"],
            (name, "headings"),
        )
        formula_rows = ws.iter_rows(min_row=7, max_row=6 + nrows, min_col=2, max_col=cols + 1)
        value_rows = cw.iter_rows(min_row=7, max_row=6 + nrows, min_col=2, max_col=cols + 1)
        data[name] = [spec["headings"]]
        for i, (source, formulas, values) in enumerate(
            zip(spec["rows"], formula_rows, value_rows, strict=True), start=7
        ):
            row = []
            for j, (e, f, v) in enumerate(zip(source, formulas, values, strict=True), start=2):
                must(v.data_type != "e", (name, i, j, v.value))
                if isinstance(e, dict):
                    must(f.value == e["formula"] and v.value is not None, (name, i, j, "formula"))
                    formula_count += 1
                else:
                    check_cell(e, v.value, (name, i, j, e, v.value))
                row.append(v.value)
            data[name].append(row)
    for r, ref in zip(data["Objective Function"][1:], audit["economics"], strict=True):
        for actual, known in (
            (r[4], ref["investment"]),
            (r[5], ref["transport"]),
            (r[7], ref["economic"]),
            (r[12], ref["reconstructed_BRL"]),
        ):
            must(
                isclose(actual, known, abs_tol=0.02, rel_tol=2e-15),
                (r[0], "objective workbook formula"),
            )
        # Subtraction of close values can round away a tiny residual in Excel.
        resolution = max(0.02, abs(ref["incumbent_BRL"]) * 8e-15)
        must(
            abs(r[16] - ref["residual_BRL"]) <= resolution and r[18] == "Reconciled",
            (r[0], "check"),
        )
    for name, row in zip(("vss", "evpi"), data["Stochastic Analysis"][-2:], strict=True):
        must(
            all(
                isclose(x, y, abs_tol=0.01)
                for x, y in zip(
                    row[7:9], audit["value_of_information"]["metrics_BRL"][name], strict=True
                )
            ),
            (name, "interval"),
        )
    expected.close()
    cached.close()
    return data, formula_count


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("workbook", type=Path)
    parser.add_argument("tables", type=Path)
    parser.add_argument("audit", type=Path)
    parser.add_argument("csv_archive", type=Path)
    parser.add_argument("receipt", type=Path)
    args = parser.parse_args()
    audit = read_json(args.audit)
    tables = read_json(args.tables)
    data, formula_count = verify(args.workbook, tables, audit)
    with ZipFile(args.csv_archive, "w", compression=ZIP_DEFLATED, compresslevel=6) as archive:
        for name, rows in data.items():
            text = io.StringIO(newline="")
            csv.writer(text).writerows(rows)
            archive.writestr(
                name.lower().replace(" ", "_") + ".csv", text.getvalue().encode("utf-8-sig")
            )
    with args.workbook.open("rb") as stream:
        workbook_hash = file_digest(stream, "sha256").hexdigest()
    with args.csv_archive.open("rb") as stream:
        csv_archive_hash = file_digest(stream, "sha256").hexdigest()
    receipt = {
        "date": "2026-12-14",
        "workbook_sha256": workbook_hash,
        "csv_archive_sha256": csv_archive_hash,
        "sheet_count": len(data),
        "verified_formulas": formula_count,
        "rows_by_sheet": {k: len(v) - 1 for k, v in data.items()},
        "objective_cases": len(audit["economics"]),
        "max_absolute_objective_residual_BRL": max(
            abs(r["residual_BRL"]) for r in audit["economics"]
        ),
        "objective_residuals_BRL": [
            {
                "case": r["case"],
                "job": r["job"],
                "residual": r["residual_BRL"],
                "tolerance": r["tolerance_BRL"],
            }
            for r in audit["economics"]
        ],
        "numeric_bounds_BRL": audit["value_of_information"]["metrics_BRL"],
        "new_optimizer_calls": 0,
        "normalized_input_manifest_sha256": audit["source"]["input_manifest_sha256"],
        "evidence_a1_a5_manifest_sha256": audit["source"]["a1_a5_manifest_sha256"],
    }
    args.receipt.write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(receipt, indent=2))


if __name__ == "__main__":
    main()
