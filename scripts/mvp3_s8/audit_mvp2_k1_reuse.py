"""Audit archived MVP2 STO vectors against MVP3 chronological K1 data without a solver."""

import argparse
import csv
import io
import json
import math
import tarfile
from collections import defaultdict
from hashlib import file_digest, sha256
from itertools import product
from pathlib import Path
from zipfile import ZipFile

CASES = {
    300: (2218193, "scalar-h300-30h-evidence.tar.gz"),
    400: (2219884, "scalar-h400-8h-evidence.tar.gz"),
    500: (2220382, "scalar-h500-8h-evidence.tar.gz"),
}
MANIFEST_SHA = "4889bfee9928c86d91319edbbfca46c6be847f45898cae40f62f9b17c3861354"
PREFIX = "inputs/normalized-v2/"
FAMILIES = {"OW": "OD", "WD": "DC", "WW": "DD"}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def table(blob):
    return csv.DictReader(io.TextIOWrapper(io.BytesIO(blob), encoding="utf-8-sig"))


def read_bundle(path):
    with ZipFile(path) as archive:
        manifest = archive.read(PREFIX + "manifest.json")
        require(sha256(manifest).hexdigest() == MANIFEST_SHA, "Wrong MVP3 input manifest")
        hashes = json.loads(manifest)["files"]

        def rows(name):
            raw = archive.read(PREFIX + name)
            require(sha256(raw).hexdigest() == hashes[name], f"Wrong dataset member: {name}")
            return table(raw)

        sets = defaultdict(list)
        for r in rows("sets.csv"):
            h = int(r["population"])
            if h in CASES and r["mode"] == "sto":
                sets[h, r["field"]].append((int(r["position"]), r["value"]))
        parameters = defaultdict(dict)
        for r in rows("parameters.csv"):
            h = int(r["population"])
            if h not in CASES or r["mode"] != "sto":
                continue
            name = r["field"]
            if name in {"max_candidate_capacity", "max_expand_capacity", "initial_inventory"}:
                key = json.loads(r["key_json"])
                parameters[h, name][tuple(key) if isinstance(key, list) else key] = float(
                    r["value"]
                )
        routes = defaultdict(set)
        for r in rows("arcs.csv"):
            h = int(r["population"])
            if h in CASES and r["arc_active"] == "1" and r["arc_family"] in FAMILIES:
                routes[h].add(
                    (FAMILIES[r["arc_family"]], r["origin_id"], r["destination_id"], r["product"])
                )
    ordered = {k: [v for _, v in sorted(items)] for k, items in sets.items()}
    return ordered, parameters, routes


def read_archive(path, h, review, arm):
    with path.open("rb") as f:
        require(
            file_digest(f, "sha256").hexdigest() == review["archive_sha256"],
            f"Wrong original archive hash: h{h}",
        )
    candidate = f"scalar_h{h}_t1"
    prefix = f"cases/{candidate}/"
    vector = {"flows.csv", "inventories.csv", "warehouse_decisions.csv"}
    wanted = vector | {
        "input_receipt.json",
        "independent_validation.json",
        "run_summary.json",
        "warehouses_used.csv",
    }
    blobs = {}
    with tarfile.open(path, "r|gz") as archive:
        for member in archive:
            if not member.isfile() or not member.name.startswith(prefix):
                continue
            leaf = member.name.rsplit("/", 1)[-1]
            if leaf in wanted:
                require(leaf not in blobs, f"Duplicate evidence: {leaf}")
                blobs[leaf] = archive.extractfile(member).read()
            if blobs.keys() == wanted:
                break
    require(blobs.keys() == wanted, "Incomplete archived evidence")
    hashes = review.get("decision_artifact_sha256") or arm["decision_artifact_sha256"]
    for key in vector:
        require(sha256(blobs[key]).hexdigest() == hashes[key], f"Wrong vector hash: {key}")
    expected = review.get("original_validation_sha256") or arm["original_validation_sha256"]
    require(
        sha256(blobs["independent_validation.json"]).hexdigest() == expected,
        "Wrong original validation hash",
    )
    receipt = json.loads(blobs["independent_validation.json"])
    require(
        receipt["status"] == "accepted" and receipt["failed_check_count"] == 0,
        "Original vector was not accepted",
    )
    return blobs, receipt


def inspect_balance(blobs, periods, warehouse, scenarios, products, initial, allowed):
    net = defaultdict(float)
    anachronistic = set()
    for row in table(blobs["flows.csv"]):
        scenario, product_id, period = row["scenario"], row["product"], row["period"]
        kind, value = row["route_type"], float(row["value"])
        require(math.isfinite(value) and value >= -1e-5, "Invalid archived flow")
        require(
            scenario in scenarios and product_id in products and period in periods,
            "Unexpected index in archived flow",
        )
        if kind == "OD":
            a, b = row["origin"], row["warehouse"]
            net[scenario, b, product_id, period] += value
        elif kind == "DC":
            a, b = row["warehouse"], row["customer"]
            net[scenario, a, product_id, period] -= value
        elif kind == "DD":
            a, b = row["warehouse_from"], row["warehouse_to"]
            net[scenario, a, product_id, period] -= value
            net[scenario, b, product_id, period] += value
        else:
            raise ValueError(f"Unexpected flow in W: {kind}")
        if value > 1e-5 and (kind, a, b, product_id) not in allowed:
            anachronistic.add((kind, a, b, product_id))

    inv = {}
    for row in table(blobs["inventories.csv"]):
        key = tuple(row[k] for k in ("scenario", "warehouse", "product", "period"))
        require(key not in inv, "Repeated historical inventory index")
        value = float(row["value"])
        require(math.isfinite(value) and value >= -1e-5, "Invalid archived inventory")
        inv[key] = value

    def evaluate(order):
        failed = negative = rows = 0
        maximum = lowest = 0.0
        for s, w, p in product(scenarios, warehouse, products):
            previous = rebuilt = initial.get((w, p), 0.0)
            for t in order:
                key = (s, w, p, t)
                actual = inv.get(key, 0.0)
                change = net.get(key, 0.0)
                expected = previous + change
                residual = abs(actual - expected)
                failed += residual > 1e-5 + 1e-8 * max(abs(actual), abs(expected))
                maximum = max(maximum, residual)
                rebuilt += change
                negative += rebuilt < -1e-5
                lowest = min(lowest, rebuilt)
                previous = actual
                rows += 1
        return {
            "rows": rows,
            "original_inventory_balance_failures": failed,
            "max_balance_residual_t": maximum,
            "negative_slots_if_inventory_rebuilt_with_same_flows": negative,
            "lowest_inventory_if_rebuilt_t": lowest,
        }

    return evaluate(periods), evaluate(sorted(periods)), len(anachronistic)


def audit(args, h, sets, params, routes):
    job, filename = CASES[h]
    review_path = args.reviews / f"scalar_h{h}_{job}_review.json"
    review = json.loads(review_path.read_bytes())
    arm = next(record for record in review["arms"] if record["threads"] == 1)
    blobs, cert = read_archive(args.archives / filename, h, review, arm)
    run = json.loads(blobs["run_summary.json"])
    require(str(run["slurm_job_id"]) == str(job), "Unexpected original job")
    exp = json.loads(blobs["input_receipt.json"])
    first_seen, chronological, new_arcs = inspect_balance(
        blobs,
        sets[h, "periods"],
        sets[h, "warehouses"],
        sets[h, "scenarios"],
        sets[h, "products"],
        params[h, "initial_inventory"],
        routes[h],
    )
    historic = list(table(blobs["warehouses_used.csv"]))
    require(
        {r["warehouse_id"] for r in historic} == set(sets[h, "warehouses"]),
        "Original and current warehouse membership differ",
    )
    same_order = [r["warehouse_id"] for r in historic] == sets[h, "warehouses"]
    decision = list(table(blobs["warehouse_decisions.csv"]))
    violations = {}
    for field, cap in (
        ("candidate_capacity", "max_candidate_capacity"),
        ("expansion_capacity", "max_expand_capacity"),
    ):
        excess = [float(r[field]) - params[h, cap].get(r["warehouse"], 0) for r in decision]
        violations[field] = {
            "rows_over_1e_minus_5_t": sum(x > 1e-5 for x in excess),
            "largest_excess_t": max(0.0, *excess),
        }
    original_contract = exp["mathematical_contract"]
    return {
        "h": h,
        "original_job": job,
        "source_commit": review["source_commit"],
        "archive_sha256": review["archive_sha256"],
        "original_model_scope": "MVP2 STO/W, neutral policy, unscaled investment ceilings",
        "same_warehouse_membership": True,
        "same_warehouse_order": same_order,
        "first_stage_k1_capacity_checks": violations,
        "original_validation": cert["status"],
        "original_penalty_rates": review["penalty_rates"],
        "original_policy": {
            k: exp["experiment"]["model"].get(k)
            for k in (
                "mode",
                "objective_policy",
                "terminal_inventory_policy",
                "capacity_coupling_policy",
                "use_direct_origin_customer",
                "use_warehouse_transshipment",
            )
        },
        "original_penalty_scope": original_contract["penalty_scope"],
        "observed_original": {
            k: run[k]
            for k in (
                "objective_value",
                "objective_bound",
                "mip_gap",
                "economic_cost",
                "domestic_service_level",
                "total_unmet_demand",
                "emergency_static_capacity",
                "emergency_reception_capacity",
            )
        },
        "historical_model_had_shipping_slack": False,
        "predecessors_changed_by_calendar_sort": sum(
            (dict(zip(sets[h, "periods"][1:], sets[h, "periods"][:-1], strict=True))).get(t)
            != next_prev
            for t, next_prev in zip(
                sorted(sets[h, "periods"]), [None] + sorted(sets[h, "periods"])[:-1], strict=True
            )
        ),
        "original_period_order_replay": first_seen,
        "mvp3_chronological_order_replay": chronological,
        "archived_positive_product_arcs_not_in_mvp3_frozen_graph": new_arcs,
        "admitted_as_mvp3_k1_result": False,
    }


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("archives", "bundle", "reviews", "receipt"):
        p.add_argument(name, type=Path)
    args = p.parse_args()
    sets, params, routes = read_bundle(args.bundle)
    result = {
        "scope": "MVP2 historical evidence and MVP3 reuse audit",
        "mvp3_manifest_sha256": MANIFEST_SHA,
        "solver_runs": 0,
        "cases": [],
    }
    for h in CASES:
        record = audit(args, h, sets, params, routes)
        result["cases"].append(record)
        print(
            json.dumps(
                {
                    "h": h,
                    "sequences": [
                        record["original_period_order_replay"],
                        record["mvp3_chronological_order_replay"],
                    ],
                    "capacity": record["first_stage_k1_capacity_checks"],
                }
            ),
            flush=True,
        )
    with args.receipt.open("x", encoding="utf-8") as out:
        json.dump(result, out, indent=2)
        out.write("\n")


if __name__ == "__main__":
    main()
