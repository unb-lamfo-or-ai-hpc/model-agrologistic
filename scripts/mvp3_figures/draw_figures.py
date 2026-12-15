"""Vector figures for the chronological Agrologistic MVP3 comparison."""

from __future__ import annotations

import gzip
import json
from math import ceil, floor, fsum, log1p, log10, sqrt
from statistics import mean

from pyproj import Transformer
from reportlab.lib.colors import HexColor
from reportlab.pdfgen import canvas
from shapely.geometry import shape
from shapely.ops import transform

W, H = 840, 530
INK, MUTED, GRID, WHITE = "#122C3C", "#466271", "#DBE4E8", "#FFFFFF"
TEAL, BLUE, AMBER, RED, PLUM, OLIVE, GRAY = (
    "#007F79",
    "#285E9B",
    "#B46C23",
    "#AC3B45",
    "#795386",
    "#697747",
    "#A1B2BD",
)
COLORS = [TEAL, BLUE, AMBER, RED, PLUM, OLIVE, GRAY]
COLORS_MODE = {"DET": BLUE, "STO": TEAL}


def ink(pdf, color=INK):
    pdf.setFillColor(HexColor(color))
    pdf.setStrokeColor(HexColor(color))


def txt(pdf, x, y, value, size=10, color=INK, bold=False, align="left"):
    ink(pdf, color)
    pdf.setFont("Helvetica-Bold" if bold else "Helvetica", size)
    {"left": pdf.drawString, "right": pdf.drawRightString, "center": pdf.drawCentredString}[align](
        x, y, str(value)
    )


def line(pdf, x1, y1, x2, y2, color=GRID, width=0.7):
    ink(pdf, color)
    pdf.setLineWidth(width)
    pdf.line(x1, y1, x2, y2)


def rect(pdf, x, y, w, h, color):
    ink(pdf, color)
    pdf.rect(x, y, w, h, stroke=0, fill=1)


def dot(pdf, x, y, color, radius=3.5, hollow=False):
    ink(pdf, color)
    pdf.setLineWidth(1)
    pdf.circle(x, y, radius, stroke=1, fill=int(not hollow))


def legend(pdf, x, y, entries):
    for label, color in entries:
        rect(pdf, x, y - 1, 8, 8, color)
        txt(pdf, x + 13, y - 1, label, 8.5)
        x += 24 + pdf.stringWidth(label, "Helvetica", 8.5)


def page(pdf, number, title, intro):
    rect(pdf, 0, 0, W, H, WHITE)
    txt(pdf, 48, 484, f"{number}   {title}", 21, bold=True)
    txt(pdf, 48, 457, intro, 10.5, MUTED)
    line(pdf, 48, 440, 792, 440)


def foot(pdf, source, interpretation):
    line(pdf, 48, 65, 792, 65)
    txt(pdf, 48, 48, interpretation, 9, INK)
    txt(pdf, 48, 30, source, 8, MUTED)


def ticks(low, high):
    delta = max(high - low, 1e-15)
    step0 = 10 ** floor(log10(delta / 4))
    step = next(m * step0 for m in (1, 2, 2.5, 5, 10) if m * step0 >= delta / 4)
    return [n * step for n in range(ceil(low / step - 1e-9), floor(high / step + 1e-9) + 1)]


def scale(low, high, x, width):
    return lambda v: x + width * (v - low) / (high - low)


def bars(pdf, box, categories, series, colors, *, unit="", stacked=False, ceiling=None):
    x, y, w, h = box
    valid = [[0 if v is None else v for v in col] for col in series]
    hi = (
        ceiling
        if ceiling is not None
        else max(
            max(map(fsum, zip(*valid, strict=True))) if stacked else max(map(max, valid)), 1e-9
        )
        * 1.15
    )
    fy = scale(0, hi, y, h)
    txt(pdf, x, y + h + 13, unit, 8.5, MUTED)
    for value in ticks(0, hi):
        line(pdf, x, fy(value), x + w, fy(value))
        txt(pdf, x - 8, fy(value) - 3, f"{value:g}", 8, MUTED, align="right")
    step = w / len(categories)
    for i, label in enumerate(categories):
        cx = x + (i + 0.5) * step
        txt(pdf, cx, y - 16, label, 8.5, MUTED, align="center")
        bottom = 0
        width = step * 0.64 / (1 if stacked else len(series))
        for j, (col, color) in enumerate(zip(series, colors, strict=True)):
            val = col[i]
            offset = -width / 2 if stacked else width * (j - (len(series) - 1) / 2) - width / 2
            if val is None:
                txt(pdf, cx + offset + width / 2, y + 5, "n/a", 7, MUTED, align="center")
            elif val > 0:
                rect(
                    pdf, cx + offset, fy(bottom), width * 0.92, fy(bottom + val) - fy(bottom), color
                )
                if stacked:
                    bottom += val


def series_lines(pdf, box, cols, lo, hi, colors, label, axis_labels, values=None):
    x, y, w, h = box
    n = len(cols[0])
    fx, fy = scale(0, n - 1, x, w), scale(lo, hi, y, h)
    txt(pdf, x, y + h + 13, label, 8.5, MUTED)
    for v in ticks(lo, hi):
        line(pdf, x, fy(v), x + w, fy(v))
        txt(pdf, x - 8, fy(v) - 3, f"{v:g}", 8, MUTED, align="right")
    for i, value in axis_labels.items():
        txt(pdf, fx(i), y - 16, value, 8.5, MUTED, align="center")
    for j, (col, color) in enumerate(zip(cols, colors, strict=True)):
        for i, (a, b) in enumerate(zip(col, col[1:], strict=False)):
            line(pdf, fx(i), fy(a), fx(i + 1), fy(b), color, 1.9 if j == len(cols) - 1 else 0.9)
        if n < 12:
            for i, v in enumerate(col):
                dot(pdf, fx(i), fy(v), color)
                if values:
                    dy = 10 if j % 2 == 0 else -16
                    align = "left" if i == 0 else "right" if i == n - 1 else "center"
                    if (i == 0 and col[1] > v) or (i == n - 1 and col[i - 1] > v):
                        dy = -13
                    txt(pdf, fx(i), fy(v) + dy, values.format(v), 8, color, True, align)


def draw_money(pdf, data, number):
    scales = data["scale"]
    labels = list(scales)
    groups = list(scales.values())
    if number == "F01":
        page(
            pdf,
            number,
            "Network scale and total cost",
            "Accepted STO/P0/K4 plans, January 2021 to December 2025.",
        )
        unit = "BRL billion, cropped axis"
        for j, (field, heading) in enumerate(
            [
                ("economic", "Economic cost"),
                ("objective", "Penalized objective"),
            ]
        ):
            vs = [v[field] for v in groups]
            x = 92 + j * 385
            txt(pdf, x, 400, heading, 13, bold=True)
            series_lines(
                pdf,
                (x, 126, 298, 220),
                [vs],
                min(vs) - 2,
                max(vs) + 3,
                [TEAL if j == 0 else BLUE],
                unit,
                dict(enumerate(labels)),
                "{:.3f}",
            )
        foot(
            pdf,
            "Outputs workbook: Objective Function, case and job.",
            "The two totals coincide at displayed precision because declared penalties are zero.",
        )
    elif number == "F02":
        page(
            pdf,
            number,
            "Economic cost by component",
            "Component totals use one investment charge and probability-weighted operating cost.",
        )
        for i, (name, color) in enumerate(
            zip(("Investment", "Transport", "Storage"), COLORS[:3], strict=True)
        ):
            vals = [r["cost"][name] for r in groups]
            x = 88 + i * 252
            txt(pdf, x, 402, name, 13, bold=True)
            series_lines(
                pdf,
                (x, 127, 190, 218),
                [vals],
                min(vals) - (0.15 if i != 1 else 3),
                max(vals) + (0.21 if i != 1 else 4),
                [color],
                "BRL billion, cropped axis",
                dict(enumerate(labels)),
                "{:.2f}",
            )
        foot(
            pdf,
            "Outputs workbook: Objective Function.",
            (
                "Storage rises from h300 to h500 while investment and transport fall. The "
                "component axes have different ranges."
            ),
        )
    elif number == "F03":
        page(
            pdf,
            number,
            "What drives the h300 to h500 cost change?",
            "Signed differences describe the two accepted STO/P0/K4 networks.",
        )
        parts = ("Investment", "Transport", "Storage")
        changes = {k: scales["h500"]["cost"][k] - scales["h300"]["cost"][k] for k in parts}
        changes["Net"] = fsum(changes.values())
        fx = scale(-12, 2, 170, 590)
        for v in range(-12, 3, 2):
            line(pdf, fx(v), 123, fx(v), 395, INK if v == 0 else GRID)
            txt(pdf, fx(v), 104, f"{v:+d}" if v else "0", 8.5, MUTED, align="center")
        for i, (name, v) in enumerate(changes.items()):
            y = 370 - i * 70
            left, right = sorted((fx(0), fx(v)))
            rect(pdf, left, y - 9, right - left, 18, TEAL if v < 0 else AMBER)
            txt(pdf, 150, y - 3, name, 11, bold=name == "Net", align="right")
            txt(
                pdf,
                fx(v) + (8 if v >= 0 else -8),
                y - 3,
                f"{v:+.3f}",
                10,
                bold=True,
                align="left" if v >= 0 else "right",
            )
        txt(pdf, 170, 82, "Change from h300 to h500 (BRL billion)", 9, MUTED)
        foot(
            pdf,
            "Outputs workbook: Objective Function.",
            "The BRL 10.745 billion transport decrease drives a net decline of BRL 10.192 billion.",
        )
    elif number == "F04":
        page(
            pdf,
            number,
            "Investment by action",
            (
                "Opening/installation, expansion and bulk conversion each include any "
                "recorded fixed and variable charges."
            ),
        )
        names = ("Candidate opening and installation", "Expansion", "Bulk conversion")
        fields = (
            ("Fixed opening (BRL)", "Candidate installation (BRL)"),
            ("Fixed expansion (BRL)", "Variable expansion (BRL)"),
            ("Fixed bulk conversion (BRL)", "Variable bulk conversion (BRL)"),
        )
        vals = [[fsum(g["investment"][f] for f in pair) / 1e9 for g in groups] for pair in fields]
        legend(pdf, 96, 402, list(zip(names, COLORS[:3], strict=True)))
        bars(pdf, (94, 109, 663, 250), labels, vals, COLORS[:3], unit="BRL billion", stacked=True)
        for i, _ in enumerate(labels):
            txt(
                pdf,
                94 + (i + 0.5) * 663 / 4,
                130,
                f"{fsum(s[i] for s in vals):.3f}",
                10,
                WHITE,
                True,
                "center",
            )
        foot(
            pdf,
            "Outputs workbook: Investment Costs.",
            (
                "Candidate installation accounts for the largest share. Costs of throughput "
                "gains remain in the investment terms."
            ),
        )
    elif number == "F05":
        page(
            pdf,
            number,
            "Transport and handling by movement",
            (
                "The workbook incorporates handling in the OD and DD arc costs where the "
                "model charges it."
            ),
        )
        families = ("OD (BRL)", "DC (BRL)", "DD (BRL)", "OC (BRL)")
        legend(
            pdf,
            96,
            402,
            list(
                zip(
                    ("Origin to hub", "Hub to customer", "Hub to hub", "Origin to customer"),
                    COLORS[:4],
                    strict=True,
                )
            ),
        )
        vals = [[g["transport"][f] / 1e9 for g in groups] for f in families]
        bars(pdf, (94, 108, 663, 252), labels, vals, COLORS[:4], unit="BRL billion", stacked=True)
        foot(
            pdf,
            "Outputs workbook: Transportation Costs.",
            (
                "Arc families are additive cost components. The chart uses the total cost "
                "for each movement family."
            ),
        )


def draw_capacity(pdf, data, number):
    groups = list(data["scale"].values())
    labels = list(data["scale"])
    if number == "F06":
        page(
            pdf,
            number,
            "Declared physical quantities under P0",
            (
                "h215 accepted vectors by K. DET uses one scenario and STO uses the scenario "
                "expectation."
            ),
        )
        names = ("Domestic shortage", "Static excess", "Receiving excess", "Shipping excess")
        for i, (key, heading) in enumerate(
            zip(("domestic", "static", "reception", "shipping"), names, strict=True)
        ):
            x, y = 93 + i % 2 * 373, 280 - i // 2 * 174
            txt(pdf, x, y + 126, heading, 11, bold=True)
            values = [[r["physical"][key] for r in data["paths"][mode]] for mode in ("DET", "STO")]
            bars(
                pdf,
                (x, y, 285, 100),
                ["K1", "K2", "K3", "K4"],
                values,
                [BLUE, TEAL],
                unit="Million tonne-periods" if key == "static" else "Million tonnes",
            )
        legend(pdf, 659, 400, [("DET", BLUE), ("STO", TEAL)])
        foot(
            pdf,
            "Outputs workbook: Penalties, probability-weighted scenario horizon rows.",
            (
                "At K4 all four quantities meet the zero tolerance in both modes. Static "
                "excess uses tonne-periods."
            ),
        )
    elif number == "F07":
        page(
            pdf,
            number,
            "Capacity and average monthly use",
            "STO/P0/K4. Monthly throughput includes transfers between warehouses.",
        )
        for i, name in enumerate(("static", "receiving", "shipping")):
            x = 87 + i * 250
            txt(pdf, x, 398, name.capitalize(), 12, bold=True)
            series = [list(col) for col in zip(*(r["capacity"][name] for r in groups), strict=True)]
            bars(pdf, (x, 134, 203, 222), labels, series, [GRAY, BLUE, TEAL], unit="Million tonnes")
        legend(
            pdf,
            88,
            94,
            [
                ("Initial capacity or limit", GRAY),
                ("Regular capacity or limit", BLUE),
                ("Average monthly use", TEAL),
            ],
        )
        foot(
            pdf,
            "Outputs workbook: Static, Receiving and Shipping Capacity, Monthly Stocks, Exports.",
            (
                "Static use is closing stock. Receiving and shipping use monthly flows. "
                "Limits are summed across hubs."
            ),
        )
    else:
        page(
            pdf,
            number,
            "Installed candidates and opening flags",
            (
                "P0/K4 by accepted instance. A positive installation is required for the "
                "material count."
            ),
        )
        counts = [data["det_k4_count"], *(g["count"] for g in groups)]
        status = ["Existing warehouse", "Installed", "Opened without installation", "Closed"]
        legend(pdf, 93, 404, list(zip(status, (GRAY, TEAL, AMBER, PLUM), strict=True)))
        bars(
            pdf,
            (95, 111, 657, 247),
            ["h215 DET", *(f"{h} STO" for h in labels)],
            [[r.get(k, 0) for r in counts] for k in status],
            [GRAY, TEAL, AMBER, PLUM],
            unit="Warehouses",
            stacked=True,
        )
        for i, group in enumerate(counts):
            txt(
                pdf,
                95 + (i + 0.5) * 657 / 5,
                79,
                f"{group['Installed']} installed",
                8,
                TEAL,
                True,
                "center",
            )
        foot(
            pdf,
            "Outputs workbook: Hub Decisions and Candidate Opening Audit.",
            (
                "h215 DET has 65 positive installations and four zero-capacity opening "
                "flags. h500 STO has 251 installations."
            ),
        )


def draw_stocks(pdf, data):
    page(
        pdf,
        "F09",
        "Monthly inventories by product and scenario",
        (
            "Accepted STO/P0/K4 cases. Each panel shows all nine scenarios and their "
            "equal-weight mean."
        ),
    )
    for product, name in (("Soja", "Soybeans"), ("Milho", "Maize")):
        j = 0 if product == "Soja" else 1
        maximum = (
            max(
                v
                for s in data["stocks"].values()
                for month in s[product].values()
                for v in month.values()
            )
            / 1e6
        )
        for i, (h, p) in enumerate(data["stocks"].items()):
            x, y = 77 + i * 192, 269 - j * 173
            months = sorted(p[product])
            rows = p[product]
            scenarios = sorted(rows[months[0]])
            vs = [[rows[m][s] / 1e6 for m in months] for s in scenarios]
            means = [mean(values) for values in zip(*vs, strict=True)]
            txt(pdf, x, y + 121, f"{h}  {name}", 11, bold=True)
            series_lines(
                pdf,
                (x, y, 155, 89),
                [*vs, means],
                0,
                maximum * 1.06,
                [GRAY] * 9 + [TEAL],
                "Mt closing stock",
                {0: "2021", 24: "2023", 48: "2025"},
            )
    foot(
        pdf,
        "Outputs workbook: Monthly Stocks, scenario by month and product.",
        (
            "Thin lines show scenarios. The teal line shows the expectation. The scale "
            "is shared within each product."
        ),
    )


def draw_maps(pdf, data, boundaries):
    page(
        pdf,
        "F10",
        "Location of warehouse investment",
        "Geocoded membership and candidate installation in the four accepted STO/P0/K4 networks.",
    )
    transform_xy = Transformer.from_crs(
        "EPSG:4326",
        "+proj=aea +lat_1=-2 +lat_2=-22 +lat_0=-12 +lon_0=-54 +datum=WGS84 +units=km",
        always_xy=True,
    )
    ibge = json.loads(gzip.decompress(boundaries.read_bytes()))
    states = [
        transform(transform_xy.transform, shape(f["geometry"])).simplify(5)
        for f in ibge["features"]
        if f["level"] == "UF"
    ]
    max_size = max(r[3] for points in data["map_data"].values() for r in points)
    for i, (h, points) in enumerate(data["map_data"].items()):
        x, y = 65 + i * 192, 177

        def proj(lon, lat, sx=x, sy=y):
            return sx + (lon + 2500) * 0.037, sy + (lat + 2600) * 0.037

        txt(
            pdf,
            x,
            397,
            f"{h}  |  {data['scale'][h]['count']['Installed']} installed",
            11,
            bold=True,
        )
        for region in states:
            ink(pdf, "#EAF0F0")
            pdf.setStrokeColor(HexColor("#9CB2BC"))
            pdf.setLineWidth(0.34)
            for polygon in getattr(region, "geoms", [region]):
                path = pdf.beginPath()
                for k, position in enumerate(polygon.exterior.coords):
                    (path.lineTo if k else path.moveTo)(*proj(*position))
                path.close()
                pdf.drawPath(path, stroke=1, fill=1)
        for lon, lat, status, amount in sorted(points, key=lambda r: r[3]):
            px, py = proj(*transform_xy.transform(lon, lat))
            if status == "Installed":
                dot(pdf, px, py, TEAL, 1.55 + 3.8 * sqrt(amount / max_size))
            else:
                dot(pdf, px, py, BLUE if status == "Existing warehouse" else AMBER, 1.35, True)
    legend(
        pdf,
        66,
        133,
        [
            ("Existing warehouse", BLUE),
            ("Candidate without installation", AMBER),
            ("Positive candidate installation", TEAL),
        ],
    )
    txt(
        pdf,
        66,
        106,
        f"Largest marker: {max_size / 1e3:,.0f} kt installed. Marker size increases with capacity.",
        8.5,
        MUTED,
    )
    foot(
        pdf,
        (
            "Outputs workbook: Hub Decisions. Frozen registry v2. Boundaries: IBGE 2023, "
            "Albers equal-area projection."
        ),
        (
            "All 1,415 case memberships matched the registry. Marks represent sites with "
            "verified coordinates."
        ),
    )


def draw_efficiency(pdf, data, combined):
    number = "F11b" if combined else "F11a"
    title = (
        "Observed efficiency within common K4 menus"
        if combined
        else "Controlled comparisons of K, beta and alpha"
    )
    intro = (
        "This page shows the P0 common menu. The companion panel also covers P1 to P8."
        if combined
        else (
            "Fixed mode and h215 population. Columns hold the other controls fixed over "
            "the displayed cases."
        )
    )
    page(pdf, number, title, intro)
    e = data["efficiency"]
    panels = ["P0"] if combined else ["k", "beta", "alpha"]
    for i, mode in enumerate(("DET", "STO")):
        for j, menu in enumerate(panels):
            classified = e["menus"][mode][menu]
            obs = [e["coordinates"][k] for k in classified]
            if combined:
                x, y, w, h = 93 + i * 357, 131, 276, 222
            else:
                x, y, w, h = 91 + j * 249, 275 - i * 161, 198, 100
            txt(pdf, x, y + h + 33, f"{mode}   {e['labels'][menu]}", 10, bold=True)
            costs = [r["economic"] for r in obs]
            levels = [r["service"] for r in obs]
            xpad = max(1.0, (max(costs) - min(costs)) * 0.11)
            ypad = max(0.035, (max(levels) - min(levels)) * 0.19)
            xlo, xhi = min(costs) - xpad, max(costs) + xpad
            ylo, yhi = min(levels) - ypad, max(levels) + ypad
            fx, fy = scale(xlo, xhi, x, w), scale(ylo, yhi, y, h)
            for val in (value for value in ticks(ylo, yhi) if value <= 100):
                line(pdf, x, fy(val), x + w, fy(val))
                txt(pdf, x - 7, fy(val) - 3, f"{val:.2f}", 7.5, MUTED, align="right")
            for val in ticks(xlo, xhi):
                txt(pdf, fx(val), y - 15, f"{val:g}", 7.5, MUTED, align="center")
            txt(pdf, x, y + h + 14, "Domestic service (%)", 8, MUTED)
            if combined or i == 1:
                txt(pdf, x + w, y - 30, "Economic cost (BRL bn)", 8, MUTED, align="right")
            occupied = []
            for r in obs:
                cx, cy = fx(r["economic"]), fy(r["service"])
                dotted = bool(classified[r["case"]])
                radius = 3 + min(4, log1p(r["capacity"]) / 2)
                dot(pdf, cx, cy, COLORS_MODE[mode], radius, dotted)
                label_x = min(x + w - 10, max(x + 10, cx))
                label_positions = [cy + 10, cy - 15, cy + 25, cy - 28]
                label_y = next(
                    (
                        p
                        for p in label_positions
                        if all(abs(p - oy) > 8 or abs(label_x - ox) > 43 for ox, oy in occupied)
                    ),
                    label_positions[-1],
                )
                occupied.append((label_x, label_y))
                txt(pdf, label_x, label_y, r["label"], 7.5, MUTED, align="center")
    foot(
        pdf,
        "Outputs workbook: Efficiency Coordinates. A1-A5: interval and admissibility checks.",
        (
            "Open markers have certified dominators in the displayed set. Marker size "
            "reflects capacity-penalty magnitude."
        ),
    )


def draw_resources(pdf, data):
    page(
        pdf,
        "F12",
        "Computational effort and achieved quality",
        "Fixed-K STO/P0 cohorts. h215 ran on Intel. h300 to h500 ran on AMD.",
    )
    h_names, groups = list(data["scale"]), list(data["scale"].values())
    phases = [[], [], []]
    for v in groups:
        p = v["phases"]
        phases[0].append(p["model_build"] / 60)
        phase = p.get("optimization", p.get("optimization_wall"))
        phases[1].append(phase / 60 if phase is not None else None)
        phase = p.get("independent_validation", p.get("validation_only"))
        phases[2].append(phase / 60 if phase is not None else None)
    bars(pdf, (92, 282, 308, 96), h_names, phases, [BLUE, TEAL, AMBER], unit="Phase time (min)")
    legend(pdf, 92, 248, [("Build", BLUE), ("Optimize", TEAL), ("Validate", AMBER)])
    rss = [v["resources"]["Step MaxRSS (GiB)"] for v in groups]
    grb = [v["resources"]["Gurobi memory peak (GB)"] * 1e9 / (1024**3) for v in groups]
    bars(pdf, (476, 282, 282, 96), h_names, [rss, grb], [BLUE, PLUM], unit="Memory (GiB)")
    legend(pdf, 476, 248, [("Step MaxRSS", BLUE), ("Gurobi allocator", PLUM)])
    columns = [174, 235, 302, 372, 450, 521, 606, 680, 764]
    for x, title in zip(
        columns,
        (
            "Host",
            "Variables",
            "Rows",
            "Nonzeros",
            "Threads",
            "Final gap",
            "10% gap",
            "1% gap",
            "0.01% gap",
        ),
        strict=True,
    ):
        txt(pdf, x, 216, title, 8, bold=True, align="right")
    for i, (h, v) in enumerate(data["scale"].items()):
        y = 195 - i * 25
        r = v["resources"]
        row = [
            "Intel" if i == 0 else "AMD",
            *(f"{r[k] / 1e6:.2f}M" for k in ("Matrix columns", "Matrix rows", "Matrix nonzeros")),
            f"{r['Gurobi barrier threads']}/{r['Gurobi final threads']}",
            f"{v['final_gap'] * 100:.4f}%",
            *(
                f"{v['milestones'][k]['native'] / 60:.1f} min"
                if v["milestones"][k]["native"] is not None
                else "n/o"
                for k in ("0.1", "0.01", "0.0001")
            ),
        ]
        line(pdf, 89, y - 5, 770, y - 5)
        txt(pdf, 90, y, h, 9, bold=True)
        for x, value in zip(columns, row, strict=True):
            txt(pdf, x, y, value, 8, align="right")
    txt(
        pdf,
        89,
        96,
        (
            "Threads = barrier/final declarations. Gap milestones use native time. n/a = "
            "unavailable. n/o = unobserved."
        ),
        8,
        MUTED,
    )
    foot(
        pdf,
        "Outputs workbook: Computational Performance, Phase Telemetry and Gap Milestones.",
        (
            "Memory measures retain distinct scopes. Phase timings describe the reported "
            "hardware and instrumentation."
        ),
    )


def render(data, boundaries, path, pieces):
    calls = {f"F{i:02d}": draw_money for i in range(1, 6)}
    calls.update({f"F{i:02d}": draw_capacity for i in range(6, 9)})
    calls.update(
        {
            "F09": draw_stocks,
            "F10": draw_maps,
            "F11a": draw_efficiency,
            "F11b": draw_efficiency,
            "F12": draw_resources,
        }
    )
    all_pdf = canvas.Canvas(str(path), pagesize=(W, H), invariant=True)
    all_pdf.setTitle("Agrologistic MVP3 comparative figures")
    for number, draw in calls.items():
        file = pieces / (number + ".pdf")
        single = canvas.Canvas(str(file), pagesize=(W, H), invariant=True)
        for pdf in (single, all_pdf):
            if number in {"F09", "F12"}:
                draw(pdf, data)
            elif number == "F10":
                draw(pdf, data, boundaries)
            elif number.startswith("F11"):
                draw(pdf, data, number == "F11b")
            else:
                draw(pdf, data, number)
            pdf.showPage()
        single.save()
    all_pdf.save()
