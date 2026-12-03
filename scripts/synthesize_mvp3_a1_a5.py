"""Stream accepted MVP3 vectors into exact-sum A1-A5 accounts; never load a solver."""

from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import math
import tarfile
import time
import zipfile
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / "docs/evidence"
BASE = Path(r"C:\Users\cvict\OneDrive - unb.br\Posdoc\Temp Codex\model-agrologistic")
CACHE = ROOT / "tmp/mvp3-a1-a5-v1"
SCALE = 1 << 1074
VERSION = "exact-binary-sums-flat-records-v2"
FAMILIES = ("warehouse_decisions", "flows", "inventories", "unmet_demand", "emergency_capacity")
PENALTIES = {"unmet_demand", "emergency_static", "emergency_reception", "emergency_shipping"}


def read(path):
    return json.loads(Path(path).read_bytes())


def write(path, value):
    Path(path).write_text(
        json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n"
    )


def units(value):
    """Exact superaccumulator representation of a finite exported binary64."""
    value = float(value)
    if not math.isfinite(value):
        raise ValueError("Nonfinite original value")
    numerator, denominator = value.as_integer_ratio()
    return numerator << (1074 - (denominator.bit_length() - 1))


def number(value):
    return float(Fraction(value, SCALE))


def outward(value):
    value = float(value)
    return [math.nextafter(value, -math.inf), math.nextafter(value, math.inf)]


def inputs():
    path = ROOT / "tmp/mvp3-single-case-20261201-v2.zip"
    values, sets = {}, defaultdict(set)
    with zipfile.ZipFile(path) as archive:
        raw = archive.read("inputs/normalized-v2/manifest.json")
        manifest_sha = hashlib.sha256(raw).hexdigest()
        assert manifest_sha == "4889bfee9928c86d91319edbbfca46c6be847f45898cae40f62f9b17c3861354"
        manifest = json.loads(raw)
        for name in ("parameters.csv", "sets.csv"):
            raw = archive.read("inputs/normalized-v2/" + name)
            assert hashlib.sha256(raw).hexdigest() == manifest["files"][name]
            for row in csv.DictReader(io.StringIO(raw.decode("utf-8"))):
                if row["population"] != "215":
                    continue
                if name == "sets.csv":
                    sets[row["mode"], row["field"]].add(row["value"])
                else:
                    key = json.loads(row["key_json"])
                    values[
                        row["mode"], row["field"], tuple(key) if isinstance(key, list) else key
                    ] = float(row["value"])
    return values, sets, manifest_sha


def case_reports():
    menu = read(EVIDENCE / "mvp3_observed_frontier_20261203.json")["rows"]
    for row in menu:
        if row["profile"] in ("P1", "P2"):
            names = list(
                EVIDENCE.glob(f"mvp3_beta_{row['profile']}_{row['mode']}_K1_*_review_20261203.json")
            )
            assert len(names) == 1
            path = names[0]
        else:
            path = EVIDENCE / row["source_review"]
        report = read(path)
        a = report["archive"]
        filename = a.get("filename") or Path(a["local_path"]).name
        yield row, path, report, BASE / filename


class VectorReader:
    def __init__(self, stream):
        self.stream, self.buffer = stream, b""

    def records(self, name, counts):
        marker = b'\n  "' + name.encode() + b'": ['
        while marker not in self.buffer:
            chunk = self.stream.read(4 * 1024**2)
            if not chunk:
                raise ValueError("Missing array " + name)
            self.buffer = self.buffer[-len(marker) :] + chunk
        self.buffer = self.buffer.split(marker, 1)[1]
        separator, end_marker = b"\n    }", b"\n  ],"
        while True:
            end = self.buffer.find(end_marker)
            current = self.buffer[:end] if end >= 0 else self.buffer
            pieces = current.split(separator)
            for piece in pieces[:-1]:
                raw = piece.strip().lstrip(b",").strip() + separator
                counts[name] += 1
                if name != "warehouse_decisions" and (
                    b'"value": 0.0\n' in raw or b'"value": -0.0\n' in raw
                ):
                    continue
                yield json.loads(raw)
            tail = pieces[-1]
            if end >= 0:
                assert not tail.strip(b" \n\r,"), (name, tail[:60])
                self.buffer = self.buffer[end + len(end_marker) :]
                return
            chunk = self.stream.read(4 * 1024**2)
            if not chunk:
                raise ValueError("Incomplete array " + name)
            self.buffer = tail + chunk


def synthesize(item, data, sets, manifest_sha):
    row, review_path, report, archive_path = item
    case_id, mode = row["case"], row["mode"]
    target = CACHE / (case_id.replace("/", "-") + ".json")
    expected = report["archive"].get("sha256") or report["archive"].get("actual_sha256")
    review_sha = hashlib.sha256(review_path.read_bytes()).hexdigest()
    if target.exists():
        old = read(target)
        if (old.get("version"), old.get("archive_sha256"), old.get("review_sha256")) == (
            VERSION,
            expected,
            review_sha,
        ):
            return old
    started = time.monotonic()
    with archive_path.open("rb") as f:
        assert hashlib.file_digest(f, "sha256").hexdigest() == expected, archive_path
    counts, totals, delivered, shortages, warehouse_use = (
        Counter(),
        defaultdict(int),
        defaultdict(int),
        defaultdict(int),
        defaultdict(int),
    )
    decisions, negatives = [], defaultdict(int)
    with tarfile.open(archive_path, "r|gz") as archive:
        found = False
        for member in archive:
            if not member.name.endswith("/result.json"):
                continue
            found = True
            reader = VectorReader(archive.extractfile(member))
            for family in FAMILIES:
                for x in reader.records(family, counts):
                    if family == "warehouse_decisions":
                        decisions.append(x)
                        continue
                    s, t = x.get("scenario") or "deterministic", x["period"]
                    value = units(x["value"])
                    if value < 0:
                        negatives[family] += -value
                    if family == "emergency_capacity":
                        totals[s, "all", t, x["capacity_type"]] += max(value, 0)
                        warehouse_use[s, x["warehouse"], x["capacity_type"]] += max(value, 0)
                        continue
                    p = x["product"]
                    if family == "flows":
                        kind = x["route_type"]
                        totals[s, p, t, kind] += value
                        if kind in ("DC", "OC"):
                            family_name = (
                                "export"
                                if x["customer"] in sets[mode, "export_customers"]
                                else "served"
                            )
                            assert (
                                family_name == "export"
                                or x["customer"] in sets[mode, "domestic_customers"]
                            )
                            totals[s, p, t, family_name] += value
                            if family_name == "served":
                                delivered[s, x["customer"], p, t] += value
                        if kind in ("OD", "DD"):
                            w = x["warehouse"] if kind == "OD" else x["warehouse_to"]
                            warehouse_use[s, w, "inbound"] += value
                        if kind in ("DC", "DD"):
                            w = x["warehouse"] if kind == "DC" else x["warehouse_from"]
                            warehouse_use[s, w, "outbound"] += value
                    elif family == "inventories":
                        totals[s, p, t, "stock"] += value
                        warehouse_use[s, x["warehouse"], "stock_exposure"] += value
                    else:
                        totals[s, p, t, "unmet"] += value
                        totals[s, p, t, "positive_unmet"] += max(value, 0)
                        shortages[s, x["customer"], p, t] += value
        assert found
    coverage = report.get("dense_coverage", {}).get("vectors", {})
    assert coverage
    for key, v in coverage.items():
        assert counts[key] == v["expected"], (case_id, key, counts[key], v["expected"])
    months = sorted(sets[mode, "periods"])
    assert len(months) == 60
    scenarios = sorted(sets[mode, "scenarios"]) if mode == "sto" else ["deterministic"]
    weights = {s: data[mode, "scenario_prob", s] if mode == "sto" else 1.0 for s in scenarios}
    assert len(set(weights.values())) == 1
    products = sorted(sets[mode, "products"])
    supplies, demand_rows, initial_by_product = (
        defaultdict(int),
        defaultdict(list),
        defaultdict(int),
    )
    for (md, field, key), value in data.items():
        if md != mode:
            continue
        if field == "initial_inventory":
            initial_by_product[key[1]] += units(value)
        elif field in (
            "supply_s" if mode == "sto" else "supply",
            "demand_dom_s" if mode == "sto" else "demand_dom",
        ):
            index = key if mode == "sto" else ("deterministic", *key)
            group = index[0], index[2], index[3]
            if field.startswith("supply"):
                supplies[group] += units(value)
            else:
                demand_rows[group].append((index[1], value))
    monthly, horizon = [], []
    demand_sum, served_sum, unmet_sum, balance_budget = 0, 0, 0, Fraction(0)
    for s in scenarios:
        for p in products:
            initial = initial_by_product[p]
            previous = initial
            h = defaultdict(int)
            for t in months:
                supply = supplies[s, p, t]
                demand = 0
                for customer, value in demand_rows[s, p, t]:
                    demand += units(value)
                    lhs = delivered[s, customer, p, t] + shortages[s, customer, p, t]
                    scale = max(abs(Fraction(lhs, SCALE)), abs(Fraction.from_float(value)))
                    balance_budget += Fraction.from_float(1e-5) + Fraction.from_float(1e-8) * scale
                fields = {
                    name: totals[s, p, t, name]
                    for name in ("served", "export", "stock", "unmet", "OD", "DC", "DD", "OC")
                }
                mass = supply + previous - fields["served"] - fields["export"] - fields["stock"]
                domestic = demand - fields["served"] - fields["unmet"]
                monthly.append(
                    {
                        "scenario": s,
                        "product": p,
                        "period": t,
                        "supply_t": number(supply),
                        "demand_t": number(demand),
                        "begin_stock_t": number(previous),
                        **{k + "_t": number(v) for k, v in fields.items()},
                        "mass_residual_t": number(mass),
                        "domestic_residual_t": number(domestic),
                    }
                )
                for k, v in {
                    "supply": supply,
                    "demand": demand,
                    "served": fields["served"],
                    "export": fields["export"],
                    "unmet": fields["unmet"],
                    "positive_unmet": totals[s, p, t, "positive_unmet"],
                    "DD": fields["DD"],
                }.items():
                    h[k] += v
                previous = fields["stock"]
            demand_sum += h["demand"]
            served_sum += h["served"]
            unmet_sum += h["unmet"]
            horizon.append(
                {
                    "scenario": s,
                    "product": p,
                    **{k + "_t": number(v) for k, v in h.items()},
                    "initial_stock_t": number(initial),
                    "final_stock_t": number(previous),
                    "mass_residual_t": number(
                        h["supply"] + initial - h["served"] - h["export"] - previous
                    ),
                    "service_ratio": float(Fraction(h["served"], h["demand"])),
                    "unmet_ratio": float(Fraction(h["unmet"], h["demand"])),
                }
            )
    exact_service = Fraction(served_sum, demand_sum)
    balanced_service = Fraction(demand_sum - unmet_sum, demand_sum)
    radius = balance_budget / Fraction(demand_sum, SCALE)
    service_interval = [
        math.nextafter(float(min(exact_service, balanced_service) - radius), -math.inf),
        math.nextafter(float(max(exact_service, balanced_service) + radius), math.inf),
    ]
    v = report["validation"]
    assert (v["absolute_tolerance"], v["relative_tolerance"]) == (1e-5, 1e-8)
    reconstructed = v["reconstructed_costs"]
    reported = report.get("cost_breakdown_BRL", reconstructed)
    component_intervals = {}
    for name, value in reconstructed.items():
        old = reported[name]
        tolerance = (
            1e-5
            + v["cost_reconstruction_sparse_rounding_budgets"][name]
            + 1e-8 * max(abs(old), abs(value))
        )
        component_intervals[name] = [
            max(0.0, math.nextafter(min(value, old) - tolerance, -math.inf)),
            math.nextafter(max(value, old) + tolerance, math.inf),
        ]
    econ = [k for k in reconstructed if k not in PENALTIES]
    cap = ["emergency_static", "emergency_reception", "emergency_shipping"]
    intervals = {"service": service_interval}
    for label, names in (("economic", econ), ("capacity", cap)):
        intervals[label] = [
            math.nextafter(math.fsum(component_intervals[k][0] for k in names), -math.inf),
            math.nextafter(math.fsum(component_intervals[k][1] for k in names), math.inf),
        ]
    out = {
        "version": VERSION,
        "case": case_id,
        "mode": mode,
        "profile": row["profile"],
        "K": row["K"],
        "archive_sha256": expected,
        "review_sha256": review_sha,
        "input_manifest_sha256": manifest_sha,
        "counts": dict(counts),
        "monthly": monthly,
        "horizon": horizon,
        "decisions": decisions,
        "warehouse_use": [
            {"scenario": s, "warehouse": w, "quantity": k, "value": number(value)}
            for (s, w, k), value in warehouse_use.items()
        ],
        "negative_residue_by_family": {k: number(v) for k, v in negatives.items()},
        "component_intervals": component_intervals,
        "intervals": intervals,
        "exact_arithmetic_service_interval": outward(exact_service),
        "service_reconstruction_budget_ratio": float(radius),
        "service_ratio": float(exact_service),
        "expected_penalties_by_month": [
            {"scenario": s, "period": t, "kind": k, "quantity": number(value)}
            for (s, p, t, k), value in totals.items()
            if p == "all"
        ],
        "seconds": time.monotonic() - started,
        "optimizer_calls": 0,
    }
    write(target, out)
    print(
        json.dumps(
            {
                "case": case_id,
                "status": "accounted",
                "seconds": out["seconds"],
                "rows": len(monthly),
            }
        ),
        flush=True,
    )
    return out


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--case")
    parser.add_argument("--workers", type=int, default=2)
    args = parser.parse_args()
    CACHE.mkdir(exist_ok=True)
    data, sets, manifest_sha = inputs()
    items = [x for x in case_reports() if args.case is None or x[0]["case"] == args.case]
    assert items
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        futures = [pool.submit(synthesize, x, data, sets, manifest_sha) for x in items]
        for future in as_completed(futures):
            result = future.result()
            print(json.dumps({"completed": result["case"]}), flush=True)


if __name__ == "__main__":
    main()
