"""Literal public S1-Q fixtures and analytical witnesses; no native execution.

These controls are independent of private agricultural files and historical v4
fixtures. A feasible hand-assigned witness is not a solver result or optimum
certificate. The exact analytical targets remain prospective native controls.
"""

from __future__ import annotations

from fractions import Fraction
from math import fsum

from src.logic.effective_baseline import effective_projection, seal
from src.logic.model_config import ModelConfig
from src.logic.model_data import ModelData
from src.logic.mvp3_s1i import KEY, prepare_case
from src.logic.optimization import OptimizationResult
from src.logic.solution_validation import COST_NAMES

NATIVE_CONTROLS = (
    "zero_reference", "shipping_overflow", "reception_overflow", "static_overflow",
    "carryover_shipping", "shared_products", "candidate_K1", "candidate_K2",
)
GUARD_CONTROLS = (
    "closed_candidate", "open_zero_static", "missing_shipping", "duplicate_shipping",
    "wrong_case_identity", "changed_shipping_penalty", "positive_residue_sum",
    "negative_residue_sum",
)
EXPECTED_OBJECTIVES = {
    "zero_reference": Fraction(20), "shipping_overflow": Fraction(450020),
    "reception_overflow": Fraction(450020), "static_overflow": Fraction(405460),
    "carryover_shipping": Fraction(450470), "shared_products": Fraction(450020),
    "candidate_K1": Fraction(361270), "candidate_K2": Fraction(6310, 3),
}


def public_case(name, mode):
    """Build only named literal fixtures; there are no file/population overrides."""
    if name not in NATIVE_CONTROLS or mode not in {"det", "sto"}:
        raise ValueError("Unknown S1-Q literal public control.")
    candidate = name in {"candidate_K1", "candidate_K2"}
    w = "PUBLIC_N" if candidate else "PUBLIC_W"
    products = ["Milho", "Soja"] if name == "shared_products" else ["Milho"]
    periods = (["public-1", "public-2"]
               if name in {"carryover_shipping", "zero_reference"} else ["public-1"])
    data = ModelData(
        origins=["PUBLIC_O"], warehouses=[w],
        existing_warehouses=[] if candidate else [w],
        candidate_warehouses=[w] if candidate else [], bulk_eligible_warehouses=[],
        customers=["PUBLIC_C", "PUBLIC_X"], domestic_customers=["PUBLIC_C"],
        export_customers=["PUBLIC_X"], products=products, periods=periods,
    )
    cfg = ModelConfig(mode=mode)
    data.routes_od = {("PUBLIC_O", w, p) for p in products}
    data.routes_dc = {(w, c, p) for c in data.customers for p in products}
    data.dist_od = {("PUBLIC_O", w): 1.0}
    data.dist_dc = {(w, c): 1.0 for c in data.customers}
    data.static_capacity[w] = 0 if candidate else 1 if name == "static_overflow" else 100
    data.reception_capacity[w] = 0 if candidate or name == "reception_overflow" else 10
    data.shipping_capacity[w] = (
        0 if candidate or name in {"shipping_overflow", "carryover_shipping", "shared_products"}
        else 10)
    if candidate:
        data.max_candidate_capacity[w] = 1
        data.opening_fixed_cost[w] = 0
        data.candidate_capacity_cost[w] = 1250
    data.freight_origin["PUBLIC_O"] = 1
    data.freight_warehouse[w] = 1
    data.transshipment_cost[w] = 0
    data.emergency_static_capacity_penalty[w] = 45000
    data.emergency_reception_capacity_penalty[w] = 45000
    for p in products:
        data.storage_tariff[w, p] = 45
        data.initial_inventory[w, p] = 0
        data.unmet_demand_penalty["PUBLIC_C", p] = 90000
        for index, t in enumerate(periods):
            a = 10 / len(products) if index == 0 else 0
            d = a
            if name == "static_overflow":
                d = 0
            elif name == "carryover_shipping":
                d = 0 if index == 0 else 10
            data.supply["PUBLIC_O", p, t] = a
            data.demand_dom["PUBLIC_C", p, t] = d
            data.demand_exp["PUBLIC_X", p, t] = 0
    if mode == "sto":
        data.scenarios = [f"public-s{i}" for i in range(9)]
        data.scenario_prob = dict.fromkeys(data.scenarios, 1 / 9)
        for field in ("supply", "demand_dom", "demand_exp"):
            setattr(data, field + "_s", {
                (s, *key): value for s in data.scenarios
                for key, value in getattr(data, field).items()
            })
    data.metadata["public_qualification_fixture"] = {
        "name": name, "origin": "literal_public_numbers_not_private_agricultural_inputs",
        "native_execution_authorized": False,
    }
    baseline = seal(effective_projection(data, cfg), cfg, {"scenario_id": "baseline"})
    return prepare_case(
        baseline, cfg, K=2 if name == "candidate_K2" else 1,
        profile="P8" if name == "zero_reference" else "P0",
    ), cfg


def witness(name, mode):
    """Construct the analytical primal vector, without claiming how a solver returns."""
    data, cfg = public_case(name, mode)
    w = data.warehouses[0]
    k = float(Fraction(5, 3)) if name == "candidate_K2" else 1 if name == "candidate_K1" else 0
    scenarios = data.scenarios if mode == "sto" else [None]
    weights = data.scenario_prob if mode == "sto" else {None: 1.0}
    ext = data.metadata[KEY]
    result = OptimizationResult(
        status="feasible", model_mode=mode, solver_backend="analytical_public_witness",
        metadata={
            "evidence_kind": "manually_assigned_witness_no_optimizer",
            "mvp3_s1i_input_sha256": ext["input_sha256"],
            "mvp3_s1i_source_sha256": ext["source_sha256"],
        },
        cost_breakdown=dict.fromkeys((*COST_NAMES, "emergency_shipping"), 0.0),
        warehouse_decisions=[{
            "warehouse": w, "scenario": None, "open": 1.0, "candidate_capacity": k,
            "expand": 0.0, "expansion_capacity": 0.0, "bulkify": 0.0, "bulk_capacity": 0.0,
        }],
    )
    cost = result.cost_breakdown
    cost["candidate_capacity"] = 1250 * k
    physical_static = data.static_capacity[w] + k
    r = 30 * data.reception_capacity[w] + 6 * k
    h = 30 * data.shipping_capacity[w] + 6 * k
    for s in scenarios:
        stock = dict.fromkeys(data.products, 0.0)
        for t in data.periods:
            inbound, outbound = 0.0, 0.0
            for p in data.products:
                a, d = data.supply["PUBLIC_O", p, t], data.demand_dom["PUBLIC_C", p, t]
                stock[p] += a - d
                inbound += a
                outbound += d
                result.flows.append({
                    "scenario": s, "route_type": "OD", "origin": "PUBLIC_O",
                    "warehouse": w, "product": p, "period": t, "value": a,
                })
                for c, value in (("PUBLIC_C", d), ("PUBLIC_X", 0.0)):
                    result.flows.append({
                        "scenario": s, "route_type": "DC", "warehouse": w,
                        "customer": c, "product": p, "period": t, "value": value,
                    })
                result.inventories.append({
                    "scenario": s, "warehouse": w, "product": p, "period": t,
                    "value": stock[p],
                })
                result.unmet_demand.append({
                    "scenario": s, "customer": "PUBLIC_C", "product": p,
                    "period": t, "value": 0.0,
                })
                cost["storage"] += weights[s] * 45 * stock[p]
            cost["transport_od"] += weights[s] * inbound
            cost["transport_dc"] += weights[s] * outbound
            for kind, amount in (
                ("static", max(0.0, fsum(stock.values()) - physical_static)),
                ("reception", max(0.0, inbound - r)), ("shipping", max(0.0, outbound - h)),
            ):
                result.emergency_capacity.append({
                    "scenario": s, "warehouse": w, "period": t,
                    "capacity_type": kind, "value": amount,
                })
                cost["emergency_" + kind] += weights[s] * 45000 * amount
    result.objective_value = fsum(cost.values())
    return data, cfg, result


def catalog():
    """Sixteen prospective native controls and sixteen non-native guard controls."""
    rows = []
    for mode in ("det", "sto"):
        for name in NATIVE_CONTROLS:
            rows.append({
                "id": f"s1q-{mode}-{name}", "mode": mode, "name": name,
                "kind": "prospective_native_positive",
                "analytical_objective": float(EXPECTED_OBJECTIVES[name]),
                "expected_native_status": "OPTIMAL",
                "expected_validation_status": "accepted",
                "expected_zero_witness": name in {"zero_reference", "candidate_K2"},
                "observed_native_status": None, "observed_native_objective": None,
            })
        for name in GUARD_CONTROLS:
            rows.append({
                "id": f"s1q-{mode}-{name}", "mode": mode, "name": name,
                "kind": "non_native_guard", "observed_native_status": None,
                "expected_validation_status": (
                    "expected_preconstruction_rejection" if name == "changed_shipping_penalty"
                    else "accepted" if name.endswith("residue_sum") else "rejected"),
                "expected_zero_witness": False if name.endswith("residue_sum") else None,
            })
    return rows


def guarded_witness(name, mode):
    """Deliberate output/identity faults, never negative native solve requests."""
    from src.logic.mvp3_s1i import ZERO_TOLERANCE

    if name not in GUARD_CONTROLS:
        raise ValueError("Unknown S1-Q guard control.")
    data, cfg, result = witness(
        "candidate_K1" if name in {"closed_candidate", "open_zero_static"}
        else "zero_reference", mode,
    )
    if name in {"closed_candidate", "open_zero_static"}:
        result.warehouse_decisions[0].update(
            open=0.0 if name == "closed_candidate" else 1.0, candidate_capacity=0.0,
        )
        result.cost_breakdown["candidate_capacity"] = 0.0
        for row in result.emergency_capacity:
            if row["capacity_type"] in {"reception", "shipping"}:
                row["value"] = 10.0
    elif name == "missing_shipping":
        result.emergency_capacity.pop()
    elif name == "duplicate_shipping":
        result.emergency_capacity.append(dict(result.emergency_capacity[-1]))
    elif name == "wrong_case_identity":
        result.metadata["mvp3_s1i_input_sha256"] = "0" * 64
    elif name == "changed_shipping_penalty":
        data.metadata[KEY]["shipping_penalty_BRL_t"] = 0
    elif name in {"positive_residue_sum", "negative_residue_sum"}:
        sign = 1 if name == "positive_residue_sum" else -1
        for row in result.emergency_capacity:
            if row["capacity_type"] == "shipping":
                row["value"] = sign * 0.75 * ZERO_TOLERANCE
    # Reconcile the deliberately changed declared costs; rejection must concern
    # activation/integrity/zero aggregation, rather than an unrelated stale cost.
    probabilities = data.scenario_prob if mode == "sto" else {None: 1.0}
    for kind in ("reception", "shipping"):
        result.cost_breakdown["emergency_" + kind] = fsum(
            probabilities[row["scenario"]] * row["value"] * 45000
            for row in result.emergency_capacity if row["capacity_type"] == kind
        )
    result.objective_value = fsum(result.cost_breakdown.values())
    return data, cfg, result
