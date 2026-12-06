"""Collect accepted review summaries, without a solver or private vector import."""

from __future__ import annotations

import csv
import hashlib
import json
from math import fsum
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / "docs/evidence"


def collect():
    files = [
        "mvp3_det_k1_v2_2305143_review_20261201.json",
        "mvp3_det_k2_v2_2305301_review_20261201.json",
        "mvp3_det_k3_v2_2305326_review_20261201.json",
        "mvp3_det_k4_v2_2305484_review_20261201.json",
        "mvp3_sto_k1_v2_2305292_review_20261201.json",
        "mvp3_sto_k2_mem384_2306130_review_20261201.json",
        "mvp3_sto_k3_mem384_2306597_review_20261202.json",
        "mvp3_sto_k4_mem384_2307824_review_20261202.json",
        "mvp3_det_P3_K4_2309699_review_20261202.json",
        "mvp3_det_P4_K4_2309700_review_20261202.json",
        "mvp3_sto_P3_K4_2309701_review_20261202.json",
        "mvp3_sto_P4_K4_2309702_review_20261203.json",
    ]
    beta = json.loads((EVIDENCE / "mvp3_beta_K1_all_four_summary_20261203.json").read_bytes())
    rows = []
    for name in files:
        path = EVIDENCE / name
        data = json.loads(path.read_bytes())
        validation = data["validation"]
        assert validation["status"] == "accepted", name
        costs = validation.get("reconstructed_costs", data.get("cost_breakdown_BRL"))
        assert costs, name
        service = validation.get("service_by_scenario", [])
        if service:
            demand = fsum(r["probability"] * r["input_demand_tons"] for r in service)
            delivered = fsum(r["probability"] * r["served_tons"] for r in service)
            ratio = delivered / demand if demand > 0 else None
        else:
            ratio = data["aggregates"]["aggregate_service_ratio"]
        assert ratio is not None, name
        summary = data["summary"]
        cap = fsum(
            costs[k] for k in ("emergency_static", "emergency_reception", "emergency_shipping")
        )
        economic = fsum(
            v
            for k, v in costs.items()
            if k
            not in {"unmet_demand", "emergency_static", "emergency_reception", "emergency_shipping"}
        )
        rows.append(
            {
                "case": f"{summary['mode']}/{summary['profile']}/K{summary['K']}",
                "mode": summary["mode"],
                "profile": summary["profile"],
                "K": summary["K"],
                "economic_cost_BRL": economic,
                "aggregate_service_ratio": ratio,
                "capacity_penalty_BRL": cap,
                "gap_fraction": summary["common_relative_gap"],
                "source_review": name,
                "source_review_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
            }
        )
    for r in beta["accepted"]:
        cap = 45000 * fsum(r["penalty_quantities"][k] for k in ("static", "reception", "shipping"))
        rows.append(
            {
                "case": f"{r['mode']}/{r['profile']}/K1",
                "mode": r["mode"],
                "profile": r["profile"],
                "K": 1,
                "economic_cost_BRL": r["economic_cost_BRL"],
                "aggregate_service_ratio": r["aggregate_service_percent"] / 100,
                "capacity_penalty_BRL": cap,
                "gap_fraction": r["gap_percent"] / 100,
                "source_review": "mvp3_beta_K1_all_four_summary_20261203.json",
                "source_review_sha256": hashlib.sha256(
                    (EVIDENCE / "mvp3_beta_K1_all_four_summary_20261203.json").read_bytes()
                ).hexdigest(),
            }
        )
    assert len(rows) == 16 and len({r["case"] for r in rows}) == 16
    return rows


def dominates(a, b):
    """Point-estimate comparison only; not an interval dominance certificate."""
    x = (a["economic_cost_BRL"], -a["aggregate_service_ratio"], a["capacity_penalty_BRL"])
    y = (b["economic_cost_BRL"], -b["aggregate_service_ratio"], b["capacity_penalty_BRL"])
    return all(i <= j for i, j in zip(x, y, strict=True)) and any(
        i < j for i, j in zip(x, y, strict=True)
    )


def main():
    rows = collect()
    for row in rows:
        row["dominated_by_same_mode_K_point_estimates"] = [
            a["case"]
            for a in rows
            if (a["mode"], a["K"]) == (row["mode"], row["K"]) and dominates(a, row)
        ]
        row["conditional_cross_K_dominated_by_point_estimates"] = [
            a["case"] for a in rows if a["mode"] == row["mode"] and dominates(a, row)
        ]
    report = {
        "schema": "mvp3-observed-three-dimensional-menu-v1",
        "date": "2026-12-03",
        "dimensions": [
            "min economic cost",
            "max aggregate domestic service",
            "min capacity penalty",
        ],
        "accepted_unique_vectors": 16,
        "K_exposed": [1, 2, 3, 4],
        "rows": rows,
        "robust_interval_dominance": (
            "pending quantified per-coordinate reconstruction intervals; "
            "not inferred from native Z gaps"
        ),
        "scope": (
            "Observed point estimates by mode; fixed-K and labelled cross-K menus. "
            "Policy feasible sets differ: coordinate dominance does not certify "
            "admissibility under the comparator policy. No global Pareto certificate."
        ),
        "missing": [
            "A1-A5 full monthly/geographic synthesis",
        ],
        "reused_vectors_counted_as_new_solves": False,
        "optimizer_calls": 0,
    }
    target = EVIDENCE / "mvp3_observed_frontier_20261203.json"
    target.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    flat = [{k: v for k, v in r.items() if not isinstance(v, list)} for r in rows]
    with target.with_suffix(".csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(flat[0]))
        writer.writeheader()
        writer.writerows(flat)
    print(
        json.dumps(
            {
                "accepted": len(rows),
                "files": [str(target), str(target.with_suffix(".csv"))],
                "fixed_K_nondominated_candidates": [
                    r["case"] for r in rows if not r["dominated_by_same_mode_K_point_estimates"]
                ],
            }
        )
    )


if __name__ == "__main__":
    main()
