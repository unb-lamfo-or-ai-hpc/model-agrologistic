"""Render the verified workbook as an offline figure atlas and efficiency panel."""

from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path
from statistics import mean
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

import pymupdf
from draw_figures import render
from figure_data import assemble, digest
from plotly.offline import get_plotlyjs


def write_csv(path, records):
    with path.open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(records[0]))
        writer.writeheader()
        writer.writerows(records)


def write_support(output, data):
    scale = data["scale"]
    write_csv(
        output / "scale_cost_components.csv",
        [
            {"instance": h, "job": s["job"], **s["transport"], **s["investment"]}
            for h, s in scale.items()
        ],
    )
    write_csv(
        output / "monthly_capacity_and_use.csv",
        [
            {
                "instance": h,
                "job": s["job"],
                "capacity": k,
                "initial_Mt": value[0],
                "regular_Mt": value[1],
                "average_monthly_use_Mt": value[2],
            }
            for h, s in scale.items()
            for k, value in s["capacity"].items()
        ],
    )
    write_csv(
        output / "p0_physical_quantities.csv",
        [
            {
                "mode": mode,
                "case": r["case"],
                "job": r["job"],
                "domestic_Mt": r["physical"]["domestic"],
                "static_million_tonne_periods": r["physical"]["static"],
                "receiving_Mt": r["physical"]["reception"],
                "shipping_Mt": r["physical"]["shipping"],
            }
            for mode, path in data["paths"].items()
            for r in path
        ],
    )
    write_csv(
        output / "scale_monthly_stocks.csv",
        [
            {
                "instance": h,
                "job": scale[h]["job"],
                "product": product,
                "month": month,
                "scenario": scenario,
                "closing_stock_t": amount,
            }
            for h, products in data["stocks"].items()
            for product, months in products.items()
            for month, scenarios in sorted(months.items())
            for scenario, amount in [
                *sorted(scenarios.items()),
                ("expected", mean(scenarios.values())),
            ]
        ],
    )
    write_csv(
        output / "scale_resources.csv",
        [
            {"instance": h, **s["resources"], "final_gap_fraction": s["final_gap"]}
            for h, s in scale.items()
        ],
    )
    write_csv(
        output / "scale_timings.csv",
        [
            {"instance": h, "job": s["job"], "phase": k, "elapsed_s": v}
            for h, s in scale.items()
            for k, v in s["phases"].items()
        ],
    )
    write_csv(
        output / "scale_gap_milestones.csv",
        [
            {"instance": h, "job": s["job"], "gap_fraction": k, **v}
            for h, s in scale.items()
            for k, v in s["milestones"].items()
        ],
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for path in ("workbook", "receipt", "evidence", "registry", "boundaries", "output"):
        parser.add_argument("--" + path, type=Path, required=True)
    args = parser.parse_args()
    data = assemble(args.workbook, args.receipt, args.evidence, args.registry)
    args.output.mkdir(parents=True, exist_ok=True)
    pieces = args.output / "figures"
    pieces.mkdir(exist_ok=True)
    atlas = args.output / "agrologistic-mvp3-comparative-figures.pdf"
    render(data, args.boundaries, atlas, pieces)

    efficiency = data["efficiency"]
    adjacent = Path(__file__).with_name("efficiency_panel.html")
    payload = json.dumps(efficiency, ensure_ascii=False, allow_nan=False).replace("<", "\\u003c")
    panel = args.output / "agrologistic-mvp3-efficiency.html"
    panel.write_text(
        adjacent.read_text(encoding="utf-8")
        .replace("@@PLOTLY@@", get_plotlyjs().replace("</script", "<\\/script"))
        .replace("@@DATA@@", payload),
        encoding="utf-8",
    )
    coordinates = [
        {**{k: v for k, v in r.items() if k != "physical"}, **r["physical"]}
        for r in efficiency["coordinates"].values()
    ]
    write_csv(args.output / "efficiency_coordinates.csv", coordinates)
    write_csv(
        args.output / "efficiency_classification.csv",
        [
            {
                "mode": mode,
                "comparison": name,
                "target_K": 4 if name.startswith("P") else "",
                "case": case,
                "source_K": efficiency["coordinates"][case]["source_k"],
                "job": efficiency["coordinates"][case]["job"],
                "certified_dominated": bool(dominators),
                "dominated_by": " | ".join(dominators),
            }
            for mode, menus in efficiency["menus"].items()
            for name, comparison in menus.items()
            for case, dominators in comparison.items()
        ],
    )
    write_csv(
        args.output / "scale_figure_totals.csv",
        [
            {
                "instance": h,
                "case": s["case"],
                "job": s["job"],
                "native_objective_BRL_bn": s["objective"],
                "economic_cost_BRL_bn": s["economic"],
                "investment_BRL_bn": s["cost"]["Investment"],
                "transport_BRL_bn": s["cost"]["Transport"],
                "storage_BRL_bn": s["cost"]["Storage"],
                "installed_candidates": s["count"]["Installed"],
                "open_without_installation": s["count"].get("Opened without installation", 0),
            }
            for h, s in data["scale"].items()
        ],
    )
    write_csv(args.output / "reuse_sources.csv", efficiency["reuse"])
    write_support(args.output, data)
    with pymupdf.open(atlas) as doc:
        if len(doc) != 13 or any(len(page.get_text()) < 200 for page in doc):
            raise ValueError("Atlas pages failed document integrity check")
        for page_i in (2, 5, 8, 9, 10, 11, 12):
            doc[page_i].get_pixmap(matrix=pymupdf.Matrix(1.25, 1.25), alpha=False).save(
                args.output / f"preview-{page_i + 1:02d}.png"
            )
    bundle = args.output / "agrologistic-mvp3-figures-and-panels.zip"
    with ZipFile(bundle, "w", compression=ZIP_DEFLATED) as archive:
        for file in [
            atlas,
            panel,
            *sorted(pieces.glob("F*.pdf")),
            *sorted(args.output.glob("*.csv")),
        ]:
            info = ZipInfo(
                file.relative_to(args.output).as_posix(), date_time=(2026, 12, 15, 0, 0, 0)
            )
            archive.writestr(info, file.read_bytes(), compress_type=ZIP_DEFLATED)
    manifest = {
        "date": "2026-12-15",
        "workbook_sha256": data["workbook_sha256"],
        "registry_v2_sha256": digest(args.registry),
        "ibge_boundaries_sha256": digest(args.boundaries),
        "policy_menus_sha256": digest(args.evidence / "robust_policy_menus.json"),
        "reuse_certificates_sha256": digest(args.evidence / "P5_P8_reuse_certificates.json"),
        "figure_pages": 13,
        "unique_efficiency_vectors": len(coordinates),
        "common_k4_menus_reconciled": 18,
        "controlled_comparisons": 6,
        "certified_reuse_links": len(efficiency["reuse"]),
        "mapped_memberships": sum(len(points) for points in data["map_data"].values()),
        "new_optimizer_calls": 0,
        "outputs": {p.name: digest(p) for p in (atlas, panel, bundle)},
    }
    (args.output / "figure_receipt.json").write_text(
        json.dumps(manifest, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(manifest, indent=2))


if __name__ == "__main__":
    main()
