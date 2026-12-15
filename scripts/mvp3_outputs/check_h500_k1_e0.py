"""Reconstruct the matched h500 K1 instance from the frozen archives without a solver."""

from __future__ import annotations

import argparse
import hashlib
import importlib.abc
import json
import sys
import tarfile
import tempfile
from collections import defaultdict
from dataclasses import fields
from math import fsum
from pathlib import Path
from zipfile import ZipFile

POPULATIONS = (215, 300, 400, 500)
FAMILIES = ("od", "dc", "dd", "oc")
SOURCE_SHA = "e2d46b5bb63b956f051dd8786f6dd0dcdc1270461b0f43fd9c64e63675408665"
MANIFEST_SHA = "4889bfee9928c86d91319edbbfca46c6be847f45898cae40f62f9b17c3861354"
H500_JOB = "2316810"


def require(condition, description):
    if not condition:
        raise ValueError(description)


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


class SolverBarrier(importlib.abc.MetaPathFinder):
    """Refuse known solver imports while deriving and checking the input."""

    attempts = 0
    engines = {"gurobipy", "highspy", "pyscipopt", "pyomo", "cplex", "ortools"}

    def find_spec(self, fullname, *_):
        if fullname.split(".", 1)[0] in self.engines:
            self.attempts += 1
            raise RuntimeError(f"Solver blocked in E0: {fullname}")
        return None


def stage(source, inputs, directory):
    require(sha(source) == SOURCE_SHA, "Unexpected scale source archive")
    with ZipFile(source) as z:
        for line in z.read("SOURCE.sha256").decode("ascii").splitlines():
            digest, name = line.split("  ", 1)
            value = z.read(name)
            require(hashlib.sha256(value).hexdigest() == digest, f"Source mismatch: {name}")
            if name.startswith("src/") and name.endswith(".py"):
                destination = directory / name
                require(destination.resolve().is_relative_to(directory.resolve()), name)
                destination.parent.mkdir(parents=True, exist_ok=True)
                destination.write_bytes(value)
        qualified = json.loads(z.read("qualifications.json"))["500"]
    bundle = directory / "bundle"
    bundle.mkdir()
    prefix = "inputs/normalized-v2/"
    with ZipFile(inputs) as z:
        manifest = z.read(prefix + "manifest.json")
        require(hashlib.sha256(manifest).hexdigest() == MANIFEST_SHA, "Wrong bundle manifest")
        (bundle / "manifest.json").write_bytes(manifest)
        for name, digest in json.loads(manifest)["files"].items():
            value = z.read(prefix + name)
            require(Path(name).name == name, "Unexpected bundle member name")
            require(hashlib.sha256(value).hexdigest() == digest, name)
            (bundle / name).write_bytes(value)
    return bundle, qualified


def result_prefix(path):
    """Read the original request, case and the first-stage decisions only."""
    request, configuration = None, None
    with tarfile.open(path, "r|gz") as archive:
        for member in archive:
            if member.name.endswith("/request.json"):
                request = json.load(archive.extractfile(member))
            elif member.name.endswith("/case.json"):
                configuration = json.load(archive.extractfile(member))
            elif member.name.endswith("/result.json"):
                raw = archive.extractfile(member).read(256 * 1024)
                start = raw.index(b'"warehouse_decisions"')
                end = raw.index(b"\n  ],", start) + len(b"\n  ]")
                return request, configuration, json.loads(raw[:end] + b"\n}")
    raise ValueError("Original result member not found")


def graph_signature(data, config):
    from src.logic.mathematical_contract import canonical_hash
    from src.logic.route_filtering import select_routes

    routes = select_routes(data, config)
    edges = {}
    for family in FAMILIES:
        distances = getattr(data, f"dist_{family}")
        durations = getattr(data, f"duration_{family}")
        edges[family] = {
            arc: (distances[arc[:2]], durations.get(arc[:2])) for arc in getattr(routes, family)
        }
    digest = canonical_hash(
        {
            f: [[*arc, *weight] for arc, weight in sorted(values.items())]
            for f, values in edges.items()
        }
    )
    return edges, digest


def compare_networks(previous, current):
    return {
        f: {
            "added": len(current[f].keys() - previous[f].keys()),
            "removed": len(previous[f].keys() - current[f].keys()),
            "common_weight_changed": sum(
                current[f][arc] != previous[f][arc]
                for arc in previous[f].keys() & current[f].keys()
            ),
        }
        for f in FAMILIES
    }


def investment_screen(case, archived):
    """Check the accepted K4 decisions against the K1 ceiling without changing them."""
    from src.logic.mvp3_s1i import ZERO_TOLERANCE

    decisions = {r["warehouse"]: r for r in archived["warehouse_decisions"]}
    require(len(decisions) == 500 and set(decisions) == set(case.warehouses), "Warehouse mismatch")
    result = {}
    groups = (
        (
            "candidate_installation",
            case.candidate_warehouses,
            "candidate_capacity",
            "open",
            case.max_candidate_capacity,
        ),
        (
            "existing_expansion",
            case.existing_warehouses,
            "expansion_capacity",
            "expand",
            case.max_expand_capacity,
        ),
    )
    rejected = set()
    for label, sites, amount, binary, limit in groups:
        qty = [float(decisions[w][amount]) for w in sites]
        excesses = []
        for w, amount_t in zip(sites, qty, strict=True):
            upper = limit.get(w, 0.0) * round(decisions[w][binary])
            excess = amount_t - upper
            if excess > 1e-5 + 1e-8 * max(abs(amount_t), abs(upper)):
                rejected.add(w)
                excesses.append(excess)
        result[label] = {
            "k4_positive_sites": sum(v > ZERO_TOLERANCE for v in qty),
            "k4_total_t": fsum(qty),
            "k1_sum_of_site_ceilings_t": fsum(limit.get(w, 0.0) for w in sites),
            "sites_above_k1_ceiling": len(excesses),
            "sum_of_excesses_t": fsum(excesses),
            "max_site_excess_t": max(excesses, default=0.0),
        }
    return {"unchanged_vector_passes_investment_ceilings": not rejected, **result}


def regular_reception_screen(data, config, od, oc):
    """Bound emergency reception using mandatory supply and its direct destinations."""
    require(
        not oc and config.capacity_coupling_policy == "daily_factors", "Unexpected reception rules"
    )
    destinations = defaultdict(set)
    for origin, warehouse, product in od:
        destinations[origin, product].add(warehouse)
    eligible_bulk = set(data.bulk_eligible_warehouses) if config.allow_bulkification else set()
    candidates = set(data.candidate_warehouses)
    ceiling = {
        w: data.reception_capacity.get(w, 0.0)
        + (
            data.max_candidate_capacity.get(w, 0.0) * config.candidate_reception_daily_factor
            if w in candidates
            else 0.0
        )
        + max(
            data.max_expand_capacity.get(w, 0.0) * config.expansion_reception_daily_factor
            if config.allow_capacity_expansion
            else 0.0,
            data.max_bulk_capacity.get(w, 0.0) * config.bulkification_reception_daily_factor
            if w in eligible_bulk
            else 0.0,
        )
        for w in data.warehouses
    }
    supply = defaultdict(dict)
    for (scenario, origin, product, period), quantity in data.supply_s.items():
        if quantity > 0.0:
            supply[scenario, period][origin, product] = quantity
    counts = defaultdict(int)
    lowest_margin = {}
    for scenario, period in sorted(supply):
        quantities = supply[scenario, period]
        groups = defaultdict(list)
        for origin, product in quantities:
            groups["all_active_supply", None].append((origin, product))
            groups["by_origin", origin].append((origin, product))
            groups["by_product", product].append((origin, product))
            groups["by_origin_product", (origin, product)].append((origin, product))
        for (family, _), keys in groups.items():
            reachable = set().union(*(destinations[key] for key in keys))
            required = fsum(quantities[key] for key in keys)
            capacity = config.operating_days(period) * fsum(ceiling[w] for w in reachable)
            margin = capacity - required
            counts[family] += 1
            if family not in lowest_margin or margin < lowest_margin[family]["margin_t"]:
                lowest_margin[family] = {
                    "scenario": scenario,
                    "period": period,
                    "supply_t": required,
                    "optimistic_regular_reception_t": capacity,
                    "reachable_warehouses": len(reachable),
                    "margin_t": margin,
                }
    return {
        "checks": dict(counts),
        "tightest_cuts": lowest_margin,
        "emergency_reception_lower_bound_t_in_one_scenario_period": max(
            0.0, max(-row["margin_t"] for row in lowest_margin.values())
        ),
        "method": (
            "Mandatory supply and OD-only reception. Independent optimistic investment ceilings "
            "honor local expansion/bulkification exclusion and ignore other coupled constraints."
        ),
    }


def examine(bundle, preflight, accepted, reference_path):
    from src.logic.effective_baseline import load_bundle
    from src.logic.mvp3_chronology import chronological_baseline, require_calendar_order
    from src.logic.mvp3_s1i import prepare_case, verify_case
    from src.logic.parametric_scenarios import source_identity
    from src.logic.route_coverage import build_route_coverage_audit

    require(sha(reference_path) == accepted["archive_sha256_local"], "K4 return SHA changed")
    request, config_reference, native_head = result_prefix(reference_path)
    summary = accepted["summary"]
    require(
        request is not None
        and config_reference is not None
        and (request["population"], request["mode"], request["profile"], request["K"])
        == (500, "sto", "P0", 4)
        and request["allocation"]["SLURM_JOB_ID"] == H500_JOB
        and summary["independent_validation"] == "accepted"
        and summary["satisfactory"] is True
        and request["source_sha256"] == preflight["source_sha256"] == source_identity()
        and native_head["objective_value"] == summary["objective"],
        "K4 archived identity or independent acceptance differs",
    )
    networks, previous_edges, previous_members = {}, None, None
    for h in POPULATIONS:
        baseline, cfg = load_bundle(bundle, h, "sto")
        require(
            len(baseline.existing_warehouses) == 146
            and len(baseline.candidate_warehouses) == h - 146,
            f"h{h} membership split",
        )
        require(len(baseline.warehouses) == len(set(baseline.warehouses)) == h, f"h{h} site IDs")
        members = (set(baseline.existing_warehouses), set(baseline.candidate_warehouses))
        require(
            not (members[0] & members[1]) and set(baseline.warehouses) == members[0] | members[1],
            f"h{h} category membership",
        )
        edges, digest = graph_signature(baseline, cfg)
        info = {
            "warehouses": h,
            "existing": len(members[0]),
            "candidates": len(members[1]),
            "arcs": {k.upper(): len(v) for k, v in edges.items()},
            "weighted_graph_sha256": digest,
        }
        if previous_edges is not None:
            info.update(
                {
                    "same_existing_sites": previous_members[0] == members[0],
                    "previous_candidates_nested": previous_members[1] <= members[1],
                    "graph_change_from_previous_population": compare_networks(
                        previous_edges, edges
                    ),
                }
            )
        networks[str(h)] = info
        previous_edges, previous_members = edges, members
    corrected, chronology = chronological_baseline(baseline, cfg)
    require_calendar_order(corrected)
    cases = {k: prepare_case(corrected, cfg, K=k, profile="P0") for k in (1, 4)}
    versions = {k: verify_case(value, cfg) for k, value in cases.items()}
    require(
        chronology["sha256"] == preflight["chronology_sha256"]
        and corrected.metadata["effective_baseline"]["input_sha256"]
        == preflight["corrected_baseline_sha256"]
        and versions[4] == config_reference["case"]
        and versions[4]["effective_input_sha256"]
        == summary["effective_input_sha256"]
        == request["effective_input_sha256"]
        == preflight["effective_input_sha256"],
        "Offline reconstruction did not reproduce the original K4 seal",
    )
    first, fourth = cases[1], cases[4]
    changed = {
        f.name
        for f in fields(first)
        if f.name != "metadata" and getattr(first, f.name) != getattr(fourth, f.name)
    }
    require(changed == {"max_candidate_capacity", "max_expand_capacity"}, changed)
    for name in changed:
        x, y = getattr(first, name), getattr(fourth, name)
        require(x.keys() == y.keys() and all(y[w] == 4 * cap for w, cap in x.items()), name)
    controls = first.metadata["effective_baseline"]["specification"]
    require(controls["beta"] is controls["alpha"] is None, "Expected neutral policy")
    for k in cases:
        require(
            graph_signature(cases[k], cfg)[1] == networks["500"]["weighted_graph_sha256"],
            f"K{k} graph mismatch",
        )
    reach = build_route_coverage_audit(first, cfg)["summary"]
    require(
        reach["all_active_domestic_customers_reachable"]
        and reach["all_active_export_customers_reachable"],
        "Disconnected active customers",
    )
    return {
        "population_and_weighted_graphs": networks,
        "chronology_sha256": chronology["sha256"],
        "frozen_source_sha256": source_identity(),
        "periods": len(first.periods),
        "first_period": first.periods[0],
        "last_period": first.periods[-1],
        "scenario_weights": list(first.scenario_prob.values()),
        "mode": "STO",
        "warehouse_only": True,
        "profile": "P0",
        "alpha": None,
        "beta": None,
        "only_changed_model_fields": sorted(changed),
        "k1_effective_input_sha256": versions[1]["effective_input_sha256"],
        "k4_effective_input_sha256": versions[4]["effective_input_sha256"],
        "k4_archive_sha256": accepted["archive_sha256_local"],
        "k4_job": H500_JOB,
        "k4_independent_validation": summary["independent_validation"],
        "k4_objective_lower_bound_BRL": summary["objective_bound"],
        "structural_reachability": reach,
        "candidate_and_expansion_ceiling_check": investment_screen(first, native_head),
        "k1_regular_reception_screen": regular_reception_screen(
            first, cfg, previous_edges["od"], previous_edges["oc"]
        ),
        "input_eligible": True,
        "execution_authorized": False,
        "native_model_built": False,
        "new_optimizer_calls": 0,
    }


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("source", "inputs", "reference", "scale-review", "output"):
        p.add_argument("--" + name, type=Path, required=True)
    args = p.parse_args()
    barrier = SolverBarrier()
    require(
        not any(k.split(".", 1)[0] in barrier.engines for k in sys.modules),
        "Solver already imported in current process",
    )
    sys.meta_path.insert(0, barrier)
    accepted = json.loads(args.scale_review.read_bytes())["cases"]["500"]
    with tempfile.TemporaryDirectory(
        prefix="offline-h500-", dir=args.output.resolve().parent
    ) as scratch:
        root = Path(scratch).resolve()
        bundle, preflight = stage(args.source, args.inputs, root)
        sys.path.insert(0, str(root))
        result = examine(bundle, preflight, accepted, args.reference)
    result["solver_import_attempts"] = barrier.attempts
    args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
