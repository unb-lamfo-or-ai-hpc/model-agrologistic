"""Render maps of the accepted chronological h215 vectors and v2 network membership."""

from __future__ import annotations

import argparse
import gzip
import hashlib
import json
from pathlib import Path

import numpy as np
import openpyxl
import pandas as pd
from pyproj import Transformer
from reportlab.lib.colors import HexColor
from reportlab.pdfgen import canvas
from shapely.geometry import shape
from shapely.ops import transform, unary_union


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def args():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("registry", type=Path)
    parser.add_argument("accepted_warehouse_csv", type=Path)
    parser.add_argument("ibge_boundaries", type=Path)
    parser.add_argument("output", type=Path)
    return parser.parse_args()


def main():
    options = args()
    registry_sha = digest(options.registry)
    if registry_sha != "68b9933cc171541b151b7ea60c5d0501d5cecc01675819777af1ffefc11cbe7b":
        raise ValueError("Registry v2 differs from the approved workbook.")
    workbook = openpyxl.load_workbook(options.registry, read_only=True, data_only=True)
    source = workbook["Registry"].values
    header = next(source)
    keep = ("CDA", "Latitude", "Longitude", "Em_h215", "Em_h300", "Em_h400", "Em_h500")
    slots = [header.index(name) for name in keep]
    registry = pd.DataFrame(([record[i] for i in slots] for record in source), columns=keep)
    workbook.close()
    if not registry["CDA"].is_unique:
        raise ValueError("Warehouse identifiers must be unique.")
    for h in (215, 300, 400, 500):
        col = f"Em_h{h}"
        registry[col] = registry[col].map(
            lambda value: str(value).lower() in {"1", "true", "sim", "yes"}
        )
        assert registry[col].sum() == h, (col, registry[col].sum())
    assert (registry.Em_h215 <= registry.Em_h300).all()
    assert (registry.Em_h300 <= registry.Em_h400).all()
    assert (registry.Em_h400 <= registry.Em_h500).all()

    data = pd.read_csv(options.accepted_warehouse_csv, dtype={"warehouse": str})
    maps = data[data["case"].isin(["det/P0/K4", "sto/P0/K4"])].copy()
    assert maps.groupby("mode")["warehouse"].nunique().to_dict() == {"det": 215, "sto": 215}
    assert maps.groupby("mode").size().to_dict() == {"det": 215, "sto": 215}
    assert set(maps.warehouse) == set(registry.loc[registry.Em_h215, "CDA"])
    maps = maps.merge(registry[["CDA", "Longitude", "Latitude"]], left_on="warehouse",
                      right_on="CDA", validate="many_to_one")
    maps["installed"] = maps.is_candidate & (maps.candidate_capacity > 1e-5)
    assert maps.groupby("mode").installed.sum().to_dict() == {"det": 65, "sto": 69}
    membership = registry.loc[registry.Em_h500].copy()
    assert all(np.isfinite(table[["Longitude", "Latitude"]].astype(float)).all().all()
               for table in (maps, membership))

    ibge = json.loads(gzip.decompress(options.ibge_boundaries.read_bytes()))
    albers = Transformer.from_crs(
        "EPSG:4326",
        "+proj=aea +lat_1=-2 +lat_2=-22 +lat_0=-12 +lon_0=-54 +datum=WGS84 +units=km",
        always_xy=True,
    )
    territories = [transform(albers.transform, shape(f["geometry"]))
                   for f in ibge["features"] if f["level"] == "UF"]
    boundaries = [g.simplify(3.0, preserve_topology=True) for g in territories]
    outline = unary_union(territories).simplify(2.0, preserve_topology=True)

    options.output.mkdir(parents=True, exist_ok=True)

    def plot_polygon(pdf, geom, point, fill, stroke, linewidth):
        pdf.setLineWidth(linewidth)
        pdf.setStrokeColor(HexColor(stroke))
        if fill:
            pdf.setFillColor(HexColor(fill))
        for polygon in (geom.geoms if geom.geom_type == "MultiPolygon" else [geom]):
            path = pdf.beginPath()
            for i, (x, y) in enumerate(polygon.exterior.coords):
                (path.moveTo if i == 0 else path.lineTo)(*point(x, y))
            path.close()
            pdf.drawPath(path, stroke=1, fill=int(bool(fill)))

    def panel(pdf, x0, width, title):
        scale = width / 4850
        def point(x, y):
            return x0 + (x + 2320) * scale, 41 + (y + 2620) * scale
        pdf.setFont("Helvetica-Bold", 12)
        pdf.setFillColor(HexColor("#202b36"))
        pdf.drawString(x0 + 4, 51 + width, title)
        for geom in boundaries:
            plot_polygon(pdf, geom, point, "#f0f2ef", "#b8c3c0", 0.38)
        plot_polygon(pdf, outline, point, None, "#667b7d", 0.53)
        return point

    def scatter(pdf, point, frame, color, radii, hollow=False):
        x, y = albers.transform(frame.Longitude.to_numpy(float), frame.Latitude.to_numpy(float))
        pdf.setFillColor(HexColor(color))
        pdf.setStrokeColor(HexColor(color if hollow else "#ffffff"))
        pdf.setLineWidth(0.40)
        for px, py, radius in zip(x, y, radii, strict=False):
            pdf.circle(*point(px, py), radius, stroke=1, fill=int(not hollow))

    def finish(pdf, legends):
        pdf.setFont("Helvetica", 8)
        for x, color, label, hollow in legends:
            pdf.setStrokeColor(HexColor(color))
            pdf.setFillColor(HexColor(color))
            pdf.circle(x, 27, 2.4, stroke=1, fill=int(not hollow))
            pdf.setFillColor(HexColor("#202b36"))
            pdf.drawString(x + 7, 24.5, label)
        pdf.setFont("Helvetica", 7.5)
        pdf.setFillColor(HexColor("#475962"))
        pdf.drawCentredString(
            270, 8, "State boundaries: IBGE (2023), adapted, CC BY 4.0. Equal-area projection."
        )
        pdf.save()

    fig = canvas.Canvas(
        str(options.output / "s7e_h215_candidate_investment.pdf"), pagesize=(540, 321), invariant=1
    )
    for x0, mode in zip((10, 277), ("det", "sto"), strict=False):
        group = maps[maps["mode"].eq(mode)]
        existing = group[group.is_existing]
        not_installed = group[group.is_candidate & ~group.installed]
        installed = group[group.installed].sort_values("candidate_capacity", ascending=False)
        point = panel(
            fig, x0, 250, f"{mode.upper()}  |  {int(group.installed.sum())} of 69 installed"
        )
        scatter(fig, point, existing, "#94aab4", [1.65] * len(existing))
        scatter(fig, point, not_installed, "#ad5632", [3.0] * len(not_installed), hollow=True)
        radii = 5.2 * np.sqrt(installed.candidate_capacity / maps.candidate_capacity.max())
        scatter(fig, point, installed, "#116e70", radii)
    finish(fig, [(70, "#94aab4", "Existing site", False),
                 (166, "#ad5632", "Candidate without capacity", True),
                 (320, "#116e70", "Installed capacity (disc area proportional to tonnes)", False)])

    fig = canvas.Canvas(
        str(options.output / "s7e_v2_warehouse_coverage.pdf"), pagesize=(540, 233), invariant=1
    )
    for x0, earlier, later in zip((7, 187, 367), (215, 300, 400), (300, 400, 500), strict=False):
        earlier_mask = membership[f"Em_h{earlier}"]
        later_mask = membership[f"Em_h{later}"]
        point = panel(fig, x0, 165, f"h{earlier} to h{later}  |  +{later-earlier} sites")
        earlier_sites = membership[earlier_mask]
        added = membership[later_mask & ~earlier_mask]
        scatter(fig, point, earlier_sites, "#94aab4", [1.40] * len(earlier_sites))
        scatter(fig, point, added, "#116e70", [1.90] * len(added))
    finish(fig, [(108, "#94aab4", "Retained from preceding population", False),
                 (306, "#116e70", "Added to available population", False)])

    receipt = {
        "registry_v2_sha256": registry_sha,
        "warehouse_evidence_sha256": digest(options.accepted_warehouse_csv),
        "ibge_boundary_file_sha256": digest(options.ibge_boundaries),
        "reference_cases": {"det/P0/K4": {"sites": 215, "installed_candidates": 65},
                            "sto/P0/K4": {"sites": 215, "installed_candidates": 69}},
        "memberships": [215, 300, 400, 500],
        "coverage_map_scope": (
            "Set differences in registry site membership. "
            "No claim of nested road arcs or installed capacity h300-h500."
        ),
    }
    (options.output / "s7e-map-provenance.json").write_text(
        json.dumps(receipt, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(receipt, indent=2))


if __name__ == "__main__":
    main()
