"""Build comparative figure inputs from the reviewed MVP3 outputs workbook."""

from __future__ import annotations

import json
from collections import Counter, defaultdict
from hashlib import file_digest
from math import fsum, isclose

from openpyxl import load_workbook

REFS = [
    ("h215", "sto/P0/K4"),
    ("h300", "h300/sto/P0/K4"),
    ("h400", "h400/sto/P0/K4"),
    ("h500", "h500/sto/P0/K4"),
]
BN, MT = 1e9, 1e6
COSTS = {
    "Investment": ("Investment (BRL)",),
    "Transport": ("Transport (BRL)",),
    "Storage": ("Storage (BRL)",),
    "Shortage": ("Domestic shortage (BRL)",),
    "Static excess": ("Static excess (BRL)",),
    "Receiving excess": ("Receiving excess (BRL)",),
    "Shipping excess": ("Shipping excess (BRL)",),
}
TARGETS = {
    "P0": "No policy controls",
    "P1": "Beta 90%",
    "P2": "Beta 95%",
    "P3": "Alpha 60%",
    "P4": "Alpha 50%",
    "P5": "Beta 90%, alpha 60%",
    "P6": "Beta 90%, alpha 50%",
    "P7": "Beta 95%, alpha 60%",
    "P8": "Beta 95%, alpha 50%",
}
PANEL_LABELS = {
    "k": "K1 to K4 with P0",
    "beta": "Beta at K1 with alpha disabled",
    "alpha": "Alpha at K4 with beta disabled",
    **{k: f"{k} common K4 menu" for k in TARGETS},
}


def check(condition, message):
    if not condition:
        raise ValueError(message)


def digest(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def tab(book, name):
    records = book[name].iter_rows(min_row=6, min_col=2, values_only=True)
    header = next(records)
    return [dict(zip(header, row, strict=True)) for row in records if row[0] is not None]


def pair(row):
    return row["Case"], str(row["Job"])


def index(records, key=pair):
    result = {key(row): row for row in records}
    check(len(result) == len(records), "Duplicate key in reviewed workbook")
    return result


def dominates(a, b):
    """Worst-versus-best intervals, with a strict improvement in one dimension."""
    comparisons = (
        (a["economic_high"], b["economic_low"]),
        (-a["service_low"], -b["service_high"]),
        (a["capacity_high"], b["capacity_low"]),
    )
    return all(x <= y for x, y in comparisons) and any(x < y for x, y in comparisons)


def classify(cases, coordinates):
    return {
        key: [
            other
            for other in cases
            if other != key and dominates(coordinates[other], coordinates[key])
        ]
        for key in cases
    }


def read_efficiency(book, registry, evidence, physical, objective):
    coords = {}
    for row in tab(book, "Efficiency Coordinates"):
        key, job = pair(row)
        meta = registry[key, job]
        check(meta["Disposition"] == "accepted", key)
        coords[key] = {
            "case": key,
            "job": job,
            "label": f"{meta['Profile']}/K{meta['K']}",
            "source_k": int(meta["K"]),
            "profile": meta["Profile"],
            "mode": meta["Mode"],
            "capacity": row["Capacity penalties (BRL)"] / BN,
            "capacity_low": row["Capacity lower (BRL)"] / BN,
            "capacity_high": row["Capacity upper (BRL)"] / BN,
            "economic": row["Economic cost (BRL)"] / BN,
            "economic_low": row["Economic lower (BRL)"] / BN,
            "economic_high": row["Economic upper (BRL)"] / BN,
            "service": row["Aggregate service fraction"] * 100,
            "service_low": row["Service lower fraction"] * 100,
            "service_high": row["Service upper fraction"] * 100,
            "minimum_service": row["Minimum service fraction"] * 100,
            "objective": objective[key, job]["Native incumbent (BRL)"] / BN,
            "physical": physical[key, job],
        }
    check(len(coords) == 16, "Expected 16 independently accepted coordinates")
    menus = defaultdict(dict)
    combined = json.loads((evidence / "robust_policy_menus.json").read_bytes())
    check(len(combined) == 18, "Expected 18 certified target menus")
    for record in combined:
        code = record["target_profile"]
        mode = record["mode"].upper()
        keys = record["admissible_observed_vectors"]
        check(
            all(
                coords[k]["mode"] == mode and coords[k]["source_k"] <= record["target_K"]
                for k in keys
            ),
            (mode, code),
        )
        recalculated = classify(keys, coords)
        check(recalculated == record["robustly_dominated_by"], (mode, code, recalculated))
        menus[mode][code] = recalculated
    for mode in ("DET", "STO"):
        prefix = mode.lower()
        for name, items in {
            "k": [f"P0/K{k}" for k in range(1, 5)],
            "beta": ["P0/K1", "P1/K1", "P2/K1"],
            "alpha": ["P0/K4", "P3/K4", "P4/K4"],
        }.items():
            menus[mode][name] = classify([f"{prefix}/{x}" for x in items], coords)
    reuse = []
    for row in json.loads((evidence / "P5_P8_reuse_certificates.json").read_bytes()):
        case, source, job = row["case"], row["source_case"], str(row["source_job"])
        check(
            source in coords
            and coords[source]["job"] == job
            and registry[case, job]["Original case"] == source,
            case,
        )
        reuse.append({"target": case, "source": source, "job": job})
    check(len(reuse) == 8, "Expected eight verified reuse links")
    return {"coordinates": coords, "menus": dict(menus), "reuse": reuse, "labels": PANEL_LABELS}


def expected_penalties(book):
    # Only scenario horizon rows. The same sheet also holds monthly detail.
    by = defaultdict(lambda: defaultdict(list))
    for row in tab(book, "Penalties"):
        if row["Month"] is None:
            amount = row["Declared quantity"] * row["Scenario probability"]
            by[pair(row)][row["Penalty"]].append(amount)
    result = {}
    for key, groups in by.items():
        check(set(groups) == {"domestic", "static", "reception", "shipping"}, key)
        result[key] = {k: fsum(v) for k, v in groups.items()}
    check(len(result) == 19, "Expected 16 original h215 cases and three scale cases")
    return result


def capacities(book):
    columns = {
        "Static Capacity": ("Initial capacity (t)", "Regular capacity (t)"),
        "Receiving Capacity": ("Initial rate (t/day)", "Regular period limit (t)"),
        "Shipping Capacity": ("Initial rate (t/day)", "Regular period limit (t)"),
    }
    caps = defaultdict(dict)
    for name, fields in columns.items():
        sums = defaultdict(lambda: defaultdict(list))
        for r in tab(book, name):
            for f in fields:
                sums[pair(r)][f].append(r[f])
        for k, values in sums.items():
            cap = name.split()[0].lower()
            caps[k][cap] = [fsum(values[f]) for f in fields]
            if cap in {"receiving", "shipping"}:
                caps[k][cap][0] *= 30
    # A complete network-wide monthly account avoids filling unobserved hub cells.
    use = defaultdict(lambda: defaultdict(list))
    for r in tab(book, "Exports"):
        use[pair(r)]["receiving"].append(r["OD flow (t)"] + r["DD flow (t)"])
        use[pair(r)]["shipping"].append(r["DC flow (t)"] + r["DD flow (t)"])
    stock = defaultdict(lambda: defaultdict(dict))
    for r in tab(book, "Monthly Stocks"):
        key = pair(r)
        stock[key][r["Product"]].setdefault(str(r["Month"]), {})[r["Scenario"]] = r[
            "Closing stock (t)"
        ]
        use[key]["static"].append(r["Closing stock (t)"])
    for k, series in stock.items():
        check(set(series) == {"Milho", "Soja"} and all(len(x) == 60 for x in series.values()), k)
        n = 1 if k[0].startswith("det/") else 9
        check(all(len(cell) == n for x in series.values() for cell in x.values()), k)
        for cap, value in use[k].items():
            caps[k][cap].append(fsum(value) / (n * 60))
    return caps, stock


def read_registry(path, expected_sha):
    check(digest(path) == expected_sha, "Registry v2 digest mismatch")
    book = load_workbook(path, read_only=True, data_only=True)
    records = book["Registry"].values
    fields = ("CDA", "Latitude", "Longitude", "Em_h215", "Em_h300", "Em_h400", "Em_h500")
    header = next(records)
    offsets = [header.index(field) for field in fields]
    data = {}
    memberships = {name: set() for name, _ in REFS}
    for record in records:
        code, lat, lon, *flags = [record[i] for i in offsets]
        check(code not in data, ("duplicate registry ID", code))
        data[code] = lat, lon
        for flag, (name, _) in zip(flags, REFS, strict=True):
            if str(flag).lower() in {"1", "true", "sim", "yes"}:
                memberships[name].add(code)
    book.close()
    return data, memberships


def assemble(workbook, receipt, evidence, registry_path):
    source_hash = digest(workbook)
    check(
        source_hash == json.loads(receipt.read_bytes())["workbook_sha256"], "Wrong workbook SHA-256"
    )
    book = load_workbook(workbook, read_only=True, data_only=True)
    try:
        universe = index(tab(book, "Experiment Register"))
        canonical = {k[0]: k for k, r in universe.items() if r["Disposition"] == "accepted"}
        op = index(tab(book, "Objective Function"))
        inv = index(tab(book, "Investment Costs"))
        trans = index(tab(book, "Transportation Costs"))
        physical = expected_penalties(book)
        efficiency = read_efficiency(book, universe, evidence, physical, op)
        cap, stock = capacities(book)
        warehouse = defaultdict(list)
        for row in tab(book, "Hub Decisions"):
            warehouse[pair(row)].append(row)
        profiles = index(tab(book, "Computational Performance"))
        phases = defaultdict(dict)
        for row in tab(book, "Phase Telemetry"):
            phases[pair(row)][row["Phase"]] = row["Elapsed (s)"]
        milestones = defaultdict(dict)
        for row in tab(book, "Gap Milestones"):
            milestones[pair(row)][str(row["Gap threshold fraction"])] = {
                "native": row["Native first observation (s)"],
                "application": row["Application first observation (s)"],
                "basis": row["Basis"],
            }
    finally:
        book.close()

    geo, memberships = read_registry(
        registry_path, "68b9933cc171541b151b7ea60c5d0501d5cecc01675819777af1ffefc11cbe7b"
    )
    scale, map_data, inventory = {}, {}, {}
    for h, case in REFS:
        key = canonical[case]
        obj = op[key]
        counts = Counter(r["Physical status"] for r in warehouse[key])
        parts = {name: obj[fields[0]] / BN for name, fields in COSTS.items()}
        check(
            obj["Check"] == "Reconciled"
            and isclose(fsum(parts.values()), obj["Native incumbent (BRL)"] / BN, abs_tol=1e-8),
            h,
        )
        check(all(abs(v) <= 1e-5 for v in physical[key].values()), h)
        scale[h] = {
            "case": case,
            "job": key[1],
            "economic": obj["Economic cost (BRL)"] / BN,
            "objective": obj["Native incumbent (BRL)"] / BN,
            "final_gap": obj["MIP gap fraction"],
            "cost": parts,
            "investment": inv[key],
            "transport": trans[key],
            "capacity": {k: [n / MT for n in values] for k, values in cap[key].items()},
            "count": dict(counts),
            "resources": profiles[key],
            "phases": phases[key],
            "milestones": milestones[key],
        }
        ids = [r["Warehouse ID"] for r in warehouse[key]]
        check(len(ids) == len(set(ids)) == int(h[1:]) and set(ids) == memberships[h], h)
        coordinates = []
        for r in warehouse[key]:
            lat, lon = geo[r["Warehouse ID"]]
            check(
                isinstance(lon, (int, float))
                and -75 <= lon <= -31
                and isinstance(lat, (int, float))
                and -34 <= lat <= 6,
                (h, r["Warehouse ID"]),
            )
            coordinates.append((lon, lat, r["Physical status"], r["Candidate installation (t)"]))
        map_data[h] = coordinates
        inventory[h] = stock[key]
    check(
        [scale[h]["count"].get("Installed") for h, _ in REFS] == [69, 138, 206, 251],
        "Material installations differ from the audit",
    )
    det_k4 = Counter(r["Physical status"] for r in warehouse[canonical["det/P0/K4"]])
    check(det_k4["Installed"] == 65 and det_k4["Opened without installation"] == 4, "DET flags")
    paths = {
        mode: [
            {
                "case": key[0],
                "job": key[1],
                "k": k,
                "economic": op[key]["Economic cost (BRL)"] / BN,
                "objective": op[key]["Native incumbent (BRL)"] / BN,
                "cost": {name: op[key][fields[0]] / BN for name, fields in COSTS.items()},
                "physical": {name: v / MT for name, v in physical[key].items()},
            }
            for k in range(1, 5)
            for key in [canonical[f"{mode.lower()}/P0/K{k}"]]
        ]
        for mode in ("DET", "STO")
    }
    return {
        "workbook_sha256": source_hash,
        "scale": scale,
        "det_k4_count": dict(det_k4),
        "efficiency": efficiency,
        "paths": paths,
        "map_data": map_data,
        "stocks": inventory,
    }
