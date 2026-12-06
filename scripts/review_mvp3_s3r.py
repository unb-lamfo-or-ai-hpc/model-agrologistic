"""Cross-check accepted summaries and derive stock bounds, without engine imports."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "docs/evidence/mvp3_a1_a5_20261203"
OUT = ROOT / "docs/evidence/mvp3_s3r_20261204"


def load(path):
    return json.loads(path.read_bytes())


def write(path, value):
    path.write_text(
        json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n"
    )


def rows(name):
    with (SOURCE / name).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def save_csv(name, records):
    with (OUT / name).open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(records[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(records)


def interval_dominates(a, b):
    comparisons = [
        (a["economic_upper"], b["economic_lower"]),
        (-a["service_lower"], -b["service_upper"]),
        (a["capacity_upper"], b["capacity_lower"]),
    ]
    return all(x <= y for x, y in comparisons) and any(x < y for x, y in comparisons)


def stock_lower_bound(supply, demand, initial, alpha):
    """All supply conserved, no disposal, deliveries <= demand, exports <= alpha*supply."""
    return max(0.0, math.fsum((initial, (1 - alpha) * supply, -demand)))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--deck", type=Path)
    args = parser.parse_args()
    OUT.mkdir(exist_ok=True)
    summary = load(SOURCE / "summary.json")
    manifest = load(SOURCE / "manifest.json")
    for name, digest in manifest["files"].items():
        assert hashlib.sha256((SOURCE / name).read_bytes()).hexdigest() == digest, name
    accounts = rows("A1_horizon_product_scenario.csv")
    monthly = rows("A2_monthly_product_scenario.csv")
    investments = rows("A4_warehouse_investment_use.csv")
    assert (len(accounts), len(monthly), len(investments)) == (160, 9600, 3440)
    canonical = {r["case"]: r for r in summary["coordinates"]}
    assert len(canonical) == 16
    costs = defaultdict(dict)
    for row in rows("A3_cost_components.csv"):
        costs[row["case"]][row["component"]] = float(row["BRL"])
    no_economic = {"unmet_demand", "emergency_static", "emergency_reception", "emergency_shipping"}
    for key, c in canonical.items():
        reconstructed = math.fsum(v for k, v in costs[key].items() if k not in no_economic)
        assert c["economic_lower"] <= reconstructed <= c["economic_upper"], key
        group = [r for r in accounts if r["case"] == key]
        reconstructed_service = math.fsum(float(r["served_t"]) for r in group) / math.fsum(
            float(r["demand_t"]) for r in group
        )
        assert c["service_lower"] <= reconstructed_service <= c["service_upper"], key
        assert len([r for r in investments if r["case"] == key]) == 215
        assert all(1 <= r["K"] <= 4 for r in canonical.values())
    certificates = load(SOURCE / "P5_P8_reuse_certificates.json")
    assert len(certificates) == 8
    assert len({r["case"] for r in certificates}) == 8
    for cert in certificates:
        assert cert["source_case"] in canonical and cert["source_job"] is not None
        assert all(row["accepted"] for row in cert["checks"])
        assert cert["new_optimizer_calls"] == 0 and cert["new_native_status"] is None
        assert cert["new_native_seconds"] is None
        assert (
            cert["inherited_penalized_objective_bound_BRL"]
            <= (cert["original_incumbent_penalized_objective_BRL"])
        )
    menus = load(SOURCE / "robust_policy_menus.json")
    relations = 0
    for menu in menus:
        assert menu["target_K"] == 4
        names = menu["admissible_observed_vectors"]
        controls = {
            "P0": (None, None),
            "P1": (0.9, None),
            "P2": (0.95, None),
            "P3": (None, 0.6),
            "P4": (None, 0.5),
            "P5": (0.9, 0.6),
            "P6": (0.9, 0.5),
            "P7": (0.95, 0.6),
            "P8": (0.95, 0.5),
        }
        beta, alpha = controls[menu["target_profile"]]
        expected_names = []
        for case, vector in canonical.items():
            if vector["mode"] != menu["mode"]:
                continue
            accepted = True
            for row in (r for r in accounts if r["case"] == case):
                pairs = []
                if beta is not None:
                    pairs.append(
                        (float(row["positive_unmet_t"]), (1 - beta) * float(row["demand_t"]))
                    )
                if alpha is not None:
                    pairs.append((float(row["export_t"]), alpha * float(row["supply_t"])))
                accepted = accepted and all(
                    lhs <= rhs + 1e-5 + 1e-8 * max(abs(lhs), abs(rhs)) for lhs, rhs in pairs
                )
            if accepted:
                expected_names.append(case)
        assert set(expected_names) == set(names)
        for b in names:
            assert canonical[b]["mode"] == menu["mode"]
            expected = {
                a for a in names if a != b and interval_dominates(canonical[a], canonical[b])
            }
            assert expected == set(menu["robustly_dominated_by"][b])
            relations += len(expected)
    assert len(menus) == 18 and relations == 25

    activation = []
    dormant = []
    zero = 1e-5 / (1 - 1e-8)
    for case in canonical:
        group = [r for r in investments if r["case"] == case]
        candidates = [r for r in group if r["is_candidate"] == "True"]
        flagged = [r for r in candidates if float(r["open"]) > 0.5]
        installed = [r for r in candidates if float(r["candidate_capacity"]) > zero]

        def used(row):
            return any(
                float(row.get(k) or 0) > zero
                for k in ("inbound_expected", "outbound_expected", "stock_exposure_expected")
            )

        row = {
            "case": case,
            "candidate_open_binary_flags": len(flagged),
            "physically_installed_candidates": len(installed),
            "used_candidates": sum(used(r) for r in candidates),
            "used_warehouses": sum(used(r) for r in group),
            "expanded_existing_positive_capacity": sum(
                r["is_existing"] == "True" and float(r["expansion_capacity"]) > zero for r in group
            ),
            "bulkified_positive_capacity": sum(float(r["bulk_capacity"]) > zero for r in group),
        }
        activation.append(row)
        for r in flagged:
            if float(r["candidate_capacity"]) <= zero:
                assert not used(r)
                dormant.append(
                    {
                        "case": case,
                        "warehouse": r["warehouse"],
                        "open_flag": float(r["open"]),
                        "candidate_capacity_t": float(r["candidate_capacity"]),
                        "used": False,
                    }
                )
    assert len(dormant) == 4 and {r["case"] for r in dormant} == {"det/P0/K4"}
    save_csv("A4_activation_installation_use.csv", activation)
    save_csv("A4_open_flags_without_installed_capacity.csv", dormant)
    activation_by_case = {r["case"]: r for r in activation}

    bounds, grouped = [], defaultdict(list)
    for row in accounts:
        if row["profile"] not in ("P3", "P4"):
            continue
        alpha = 0.6 if row["profile"] == "P3" else 0.5
        supply, demand, initial, actual = [
            float(row[k]) for k in ("supply_t", "demand_t", "initial_stock_t", "final_stock_t")
        ]
        lower = stock_lower_bound(supply, demand, initial, alpha)
        # This is a descriptive identity check, not a replacement primal acceptance rule.
        allowance = 1e-5 + 1e-8 * max(abs(lower), abs(actual))
        assert actual + allowance >= lower
        r = {
            "case": row["case"],
            "mode": row["mode"],
            "profile": row["profile"],
            "scenario": row["scenario"],
            "product": row["product"],
            "alpha": alpha,
            "supply_t": supply,
            "demand_t": demand,
            "initial_stock_t": initial,
            "conservation_lower_bound_final_stock_t": lower,
            "observed_final_stock_t": actual,
            "stock_above_bound_t": actual - lower,
            "unmet_t": float(row["unmet_t"]),
            "export_t": float(row["export_t"]),
        }
        bounds.append(r)
        grouped[row["case"], row["product"]].append(r)
    assert len(bounds) == 40
    expected_bounds = []
    for (case, product), group in grouped.items():
        n = len(group)
        expected_bounds.append(
            {
                "case": case,
                "product": product,
                "scenario_count": n,
                "expected_lower_bound_t": math.fsum(
                    x["conservation_lower_bound_final_stock_t"] for x in group
                )
                / n,
                "expected_final_stock_t": math.fsum(x["observed_final_stock_t"] for x in group) / n,
                "bound_at_expected_inputs_t": stock_lower_bound(
                    math.fsum(x["supply_t"] for x in group) / n,
                    math.fsum(x["demand_t"] for x in group) / n,
                    math.fsum(x["initial_stock_t"] for x in group) / n,
                    group[0]["alpha"],
                ),
                "expected_unmet_t": math.fsum(x["unmet_t"] for x in group) / n,
            }
        )
    save_csv("terminal_stock_conservation_bounds.csv", bounds)
    save_csv("terminal_stock_expected_bounds.csv", expected_bounds)
    registry = []
    for case, c in canonical.items():
        registry.append(
            {
                "case": case,
                "source_K": c["K"],
                "economic_billion_BRL": c["economic_cost_BRL"] / 1e9,
                "service_percent": 100 * c["aggregate_service_ratio"],
                "minimum_product_scenario_percent": 100
                * c["minimum_product_scenario_service_ratio"],
                "capacity_penalty_billion_BRL": c["capacity_penalty_BRL"] / 1e9,
                "gap_of_Z_percent": 100 * c["gap_fraction"],
                "static_exposure_million_t_period": c["expected_static_quantity"] / 1e6,
                "reception_million_t": c["expected_reception_quantity"] / 1e6,
                "shipping_million_t": c["expected_shipping_quantity"] / 1e6,
                "final_stock_million_t": c["expected_final_stock_t"] / 1e6,
                **{k: v for k, v in activation_by_case[case].items() if k != "case"},
            }
        )
    save_csv("canonical_claims_EN_ES.csv", registry)
    original = (ROOT / "manuscript/author-review/main.tex").read_bytes()
    prefix = original.split(b"\\section{Materials and methods}")[0]
    derivative = (ROOT / "manuscript/mvp3-review/main.tex").read_bytes()
    assert derivative[: len(prefix)] == prefix and len(prefix) == 32417
    source = {
        "schema": "mvp3-s3r-cross-review-v1",
        "date": "2026-12-04",
        "accepted_unique_vectors": 16,
        "reuse_certificates": 8,
        "horizon_rows": 160,
        "monthly_rows": 9600,
        "warehouse_rows": 3440,
        "policy_menus": 18,
        "dominance_relations_across_policy_menus": relations,
        "A4_interpretation_correction": (
            "Earlier opened_candidates counts are binary flags, not physical installations. "
            "DET/P0/K4 has 69 open flags but 65 installed candidates; four zero-capacity "
            "flags have no activity. Other 15 vectors have 69 installed candidates. "
            "Original decisions and acceptance are unchanged."
        ),
        "stock_bound_rows": len(bounds),
        "stock_bound_scope": (
            "Derived from existing accepted supply conservation, no disposal, domestic "
            "deliveries bounded by demand, alpha ceiling and nonnegative final stock. "
            "Free terminal inventory permits this accumulation; no new constraint or solve."
        ),
        "protected_prefix_bytes": len(prefix),
        "protected_prefix_sha256": hashlib.sha256(prefix).hexdigest(),
        "input_evidence_manifest_sha256": hashlib.sha256(
            (SOURCE / "manifest.json").read_bytes()
        ).hexdigest(),
        "agent_solver_calls": 0,
        "npad_actions": 0,
        "publication_authorized": False,
        "coauthor_scientific_approval": "pending",
        "merge_PR169": "not_authorized",
    }
    if args.deck:
        deck = load(args.deck)
        assert len(deck["slides"]) == 48
        source["deck_snapshot_sha256"] = hashlib.sha256(args.deck.read_bytes()).hexdigest()
        source["slides"] = 48
    write(OUT / "cross_review.json", source)
    print(json.dumps(source))


if __name__ == "__main__":
    main()
