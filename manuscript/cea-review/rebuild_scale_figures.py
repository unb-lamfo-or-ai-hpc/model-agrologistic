"""Draw the installed-capacity comparison from audited warehouse decisions."""

import argparse
import gzip
import json
from pathlib import Path

from pyproj import Transformer
from reportlab.lib.colors import HexColor
from reportlab.pdfgen.canvas import Canvas
from shapely.geometry import shape
from shapely.ops import transform

ROOT = Path(__file__).resolve().parent


def label(canvas, text, x, y, size=11, white=False):
    canvas.setFont("Helvetica", size)
    canvas.setFillColor(HexColor("#FFFFFF" if white else "#192E40"))
    canvas.drawString(x, y, text)


def render(cases, output, geometry):
    registry = json.loads(gzip.decompress(geometry.read_bytes()))
    convert = Transformer.from_crs(
        "EPSG:4326", "+proj=aea +lat_1=-2 +lat_2=-22 +lat_0=-12 +lon_0=-54 +datum=WGS84 +units=km",
        always_xy=True,
    )
    bounds = {
        f["abbreviation"]: transform(convert.transform, shape(f["geometry"])).simplify(5)
        for f in registry["features"] if f["level"] == "UF"
    }
    assert len(bounds) == 27
    assert all(set(measure) <= set(bounds) for _, measure in cases)
    colors = ["#EDF1F3", "#C9E9E2", "#82CCBB", "#389D8A", "#086B5A", "#07453D"]
    ranges = [0, 0.25, 1, 3, 6]
    min_x = min(g.bounds[0] for g in bounds.values())
    min_y = min(g.bounds[1] for g in bounds.values())
    max_x = max(g.bounds[2] for g in bounds.values())
    max_y = max(g.bounds[3] for g in bounds.values())
    scale = min(230 / (max_x - min_x), 225 / (max_y - min_y))
    canvas = Canvas(str(ROOT / output), pagesize=(780, 330), invariant=1)
    label(canvas, "New static capacity installed at candidate warehouses (Mt)", 26, 305, 16)
    for index, (title, measure) in enumerate(cases):
        x0 = 26 + 251 * index
        label(canvas, title, x0, 276, 13)
        for code, state in bounds.items():
            amount = measure.get(code, 0)
            shade = sum(amount > top for top in ranges)
            canvas.setFillColor(HexColor(colors[shade]))
            canvas.setStrokeColor(HexColor("#92A8B3"))
            canvas.setLineWidth(.55)
            for polygon in getattr(state, "geoms", [state]):
                path = canvas.beginPath()
                for pos, (x, y) in enumerate(polygon.exterior.coords):
                    draw = path.moveTo if pos == 0 else path.lineTo
                    draw(x0 + (x - min_x) * scale, 37 + (y - min_y) * scale)
                path.close()
                canvas.drawPath(path, fill=1, stroke=1)
            if code in {"GO", "MG", "MS", "MT", "PR"}:
                rp = state.representative_point()
                label(
                    canvas, code, x0 + (rp.x - min_x) * scale - 5,
                    35 + (rp.y - min_y) * scale, 7, shade > 3,
                )
    for i, caption in enumerate(("0", ">0–0.25", ">0.25–1", ">1–3", ">3–6", ">6")):
        x = 27 + 120*i
        canvas.setFillColor(HexColor(colors[i]))
        canvas.rect(x, 19, 12, 12, fill=1, stroke=0)
        label(canvas, caption, x+18, 21, 10)
    canvas.save()


def plot_costs(plans):
    canvas = Canvas(str(ROOT / "s8-scale-points.pdf"), pagesize=(780, 390), invariant=1)
    label(canvas, "Economic cost and number of installations", 27, 365, 20)
    label(canvas, "Economic cost (BRL billion)", 37, 328, 13)

    def x(sites):
        return 82 + 1.58 * (sites - 100)

    def y(cost):
        return 95 + 17 * (cost - 373)

    for value in range(374, 387, 2):
        canvas.setStrokeColor(HexColor("#DAE3E8"))
        canvas.line(78, y(value), 727, y(value))
        label(canvas, str(value), 42, y(value) - 4, 12)
    for value in range(100, 501, 50):
        label(canvas, str(value), x(value) - 9, 74, 12)

    for plan in plans:
        sites = plan["installed_candidates"]
        name = plan["case"]
        xx, yy = x(sites), y(plan["economic_brl"] / 1e9)
        color = HexColor("#12665D" if plan["four_zero"] else "#AB441C")
        canvas.setFillColor(color)
        canvas.setStrokeColor(color)
        canvas.setLineWidth(2)
        if name.endswith("K4"):
            canvas.circle(xx, yy, 5, stroke=1, fill=1)
        else:
            canvas.rect(xx - 5, yy - 5, 10, 10, stroke=1, fill=int(plan["four_zero"]))
        label_x = xx + 12 if sites < 300 else xx - 65
        label(canvas, name, label_x, yy + 9, 14)

    label(canvas, "Candidate sites with positive installed capacity", 236, 51, 13)
    label(
        canvas, "Circle: K4     Square: K1     Filled: meets all four physical tolerances",
        79, 21, 12,
    )
    canvas.save()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("geometry", type=Path)
    args = parser.parse_args()
    data = json.loads((ROOT / "scale-figure-data.json").read_bytes())
    states = data["installed_capacity_mt_by_state"]
    render([(case, states[case]) for case in ("h500/K4", "h600/K1", "h700/K1")],
           "s8-three-state-maps.pdf", args.geometry)
    plot_costs(data["observed_plans"])


if __name__ == "__main__":
    main()
