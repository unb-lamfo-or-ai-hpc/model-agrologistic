"""Opt-in S1-M data extension and finite, non-executing K decision ledger.

Historical ModelData/ModelConfig fields and v1 input identities are unchanged.
The new extension has its own seal, source identity and physical interpretation.
Nothing in this module imports an engine or starts an optimization.
"""

from __future__ import annotations

import copy
from math import fsum, isfinite

from src.logic.effective_baseline import identity, validate
from src.logic.mathematical_contract import canonical_hash
from src.logic.parametric_scenarios import (
    ParameterScenario,
    apply_scenario,
    source_identity,
    verify_scenario_record,
)

KEY = "mvp3_s1i"
SCHEMA = "agrologistic-mvp3-s1i-v1"
SHIPPING_PENALTY = 45000.0
ZERO_TOLERANCE = 1e-5 / (1 - 1e-8)
PROFILES = {
    "P0": (None, None), "P1": (0.9, None), "P2": (0.95, None),
    "P3": (None, 0.6), "P4": (None, 0.5), "P5": (0.9, 0.6),
    "P6": (0.9, 0.5), "P7": (0.95, 0.6), "P8": (0.95, 0.5),
}


def is_s1i(data):
    """Keep the reserved scenario namespace from silently becoming a legacy case."""
    provenance = data.metadata.get("effective_baseline", {})
    return KEY in data.metadata or KEY in provenance or str(
        provenance.get("scenario_id", "")).startswith("s1i-")


def _guards(data, config):
    """Revalidate the frozen assumptions behind optimality-preserving links."""
    if (
        config.mode not in {"det", "sto"}
        or config.use_direct_origin_customer or not config.use_warehouse_transshipment
        or config.candidate_capacity_mode != "scalable"
        or config.capacity_coupling_policy != "daily_factors"
        or config.terminal_inventory_policy != "free"
        or not config.allow_unmet_domestic_demand
        or not config.allow_emergency_static_capacity
        or not config.allow_emergency_reception_capacity
        or any(config.operating_days(t) != 30 for t in data.periods)
        or config.candidate_reception_daily_factor != 0.2
        or config.candidate_shipping_daily_factor != 0.2
        or config.expansion_reception_daily_factor != 0.2
        or config.expansion_shipping_daily_factor != 0.2
        or config.bulkification_reception_daily_factor != 1.0
        or config.bulkification_shipping_daily_factor != 1.0
    ):
        raise ValueError("S1-I requires the frozen W/scalable/daily/penalty assumptions.")
    if config.mode == "sto" and (
        len(data.scenarios) != 9
        or set(data.scenario_prob) != set(data.scenarios)
        or any(p != 1 / 9 for p in data.scenario_prob.values())
    ):
        raise ValueError("S1-I requires nine equiprobable STO scenarios.")
    if any(data.static_capacity[w] <= 0 for w in data.existing_warehouses):
        raise ValueError("S1-I existing warehouses require positive static capacity.")
    for w in data.candidate_warehouses:
        if (
            any(getattr(data, name).get(w, 0) != 0 for name in (
                "static_capacity", "reception_capacity", "shipping_capacity",
                "max_expand_capacity", "max_bulk_capacity"))
            or any(data.initial_inventory.get((w, p), 0) != 0 for p in data.products)
            or data.max_candidate_capacity[w] <= 0
            or data.candidate_capacity_cost[w] != 1250
        ):
            raise ValueError("S1-I candidate capacity/dominance assumptions differ.")
    if (
        any(v != 90000 for v in data.unmet_demand_penalty.values())
        or any(v != 45000 for v in data.emergency_static_capacity_penalty.values())
        or any(v != 45000 for v in data.emergency_reception_capacity_penalty.values())
        or not isfinite(config.interhub_factor) or config.interhub_factor < 0
    ):
        raise ValueError("S1-I fixed penalties/nonnegative cycle-cost assumptions differ.")
    # validate() already checks all retained distances and numerical maps.
    # The retained native builder has no investment-budget or minimum-WW-flow rows.


def availability(data, config):
    """K-independent cumulative tonnes; throughput uses a cycle-free representative."""
    result = {}
    scenarios = data.scenarios if config.mode == "sto" else ["deterministic"]
    initial = fsum(data.initial_inventory.values())
    for s in scenarios:
        cumulative = initial
        result[s] = {}
        for t in data.periods:
            values = (
                data.supply_s[s, o, p, t] if config.mode == "sto" else data.supply[o, p, t]
                for o in data.origins for p in data.products
            )
            cumulative = fsum((cumulative, fsum(values)))
            result[s][t] = cumulative
    return result


def prepare_case(baseline, config, *, K=1, profile="P0"):
    """Derive a sealed case in memory; never rewrite the original v2 source."""
    if type(K) is not int or K not in range(1, 7) or profile not in PROFILES:
        raise ValueError("S1-I accepts integer K=1..6 and the declared P0..P8 profiles.")
    if is_s1i(baseline):
        raise ValueError("Derive each S1-I case from the immutable neutral baseline.")
    baseline_hash = validate(baseline, config)
    if baseline_hash != baseline.metadata.get("effective_baseline", {}).get("input_sha256"):
        raise ValueError("S1-I baseline seal differs.")
    _guards(baseline, config)
    beta, alpha = PROFILES[profile]
    changed, _ = apply_scenario(baseline, config, ParameterScenario(
        f"s1i-{config.mode}-{profile}-K{K}",
        {"candidate_limit": K, "expansion_limit": K}, beta=beta, alpha=alpha,
        justification="S1-M extension: fourth penalty and guarded candidate links; no execution.",
    ))
    record = {
        "schema": SCHEMA, "mode": config.mode, "K": K, "profile": profile,
        "source_input_sha256": baseline_hash,
        "effective_input_sha256": identity(changed, config),
        "source_sha256": source_identity(),
        "shipping_penalty_BRL_t": SHIPPING_PENALTY,
        "shipping_penalty_origin": "researcher_S1M_fixed_not_empirical_calibration",
        "reference_candidate_tonnes": dict(baseline.max_candidate_capacity),
        "availability_tonnes": availability(changed, config),
        "execution_authorized": False,
        "proof_scope": "optimality_preserving_frozen_coefficients_not_feasible_set_identity",
    }
    record["input_sha256"] = canonical_hash(record)
    changed.metadata[KEY] = record
    changed.metadata["effective_baseline"][KEY] = {
        "schema": SCHEMA, "input_sha256": record["input_sha256"],
    }
    return changed


def verify_identity(data, config):
    """Integrity only; independent validation must reconstruct its own equations."""
    if not is_s1i(data):
        return None
    record = data.metadata.get(KEY)
    if not isinstance(record, dict):
        raise ValueError("Missing S1-I data extension.")
    payload = {k: v for k, v in record.items() if k != "input_sha256"}
    expected_marker = {"schema": SCHEMA, "input_sha256": canonical_hash(payload)}
    if (
        record.get("schema") != SCHEMA
        or record.get("input_sha256") != expected_marker["input_sha256"]
        or data.metadata.get("effective_baseline", {}).get(KEY) != expected_marker
        or record.get("effective_input_sha256") != identity(data, config)
        or record.get("source_sha256") != source_identity()
        or record.get("mode") != config.mode
        or record.get("shipping_penalty_BRL_t") != SHIPPING_PENALTY
        or record.get("execution_authorized") is not False
    ):
        raise ValueError("S1-I extension/input/source identity differs.")
    verify_scenario_record(data, config)
    spec = data.metadata["effective_baseline"]["specification"]
    k = record.get("K")
    profile = record.get("profile")
    if (
        type(k) is not int or k not in range(1, 7) or profile not in PROFILES
        or spec["multipliers"] != {"candidate_limit": k, "expansion_limit": k}
        or (spec["beta"], spec["alpha"]) != PROFILES[profile]
        or record.get("source_input_sha256")
        != data.metadata["effective_baseline"]["baseline_sha256"]
    ):
        raise ValueError("S1-I controls differ from the sealed scenario.")
    return record


def verify_case(data, config):
    """Verify all dominance guards and derived bounds before native construction."""
    record = verify_identity(data, config)
    if record is None:
        return None
    if validate(data, config) != data.metadata["effective_baseline"]["input_sha256"]:
        raise ValueError("S1-I effective data changed after sealing.")
    _guards(data, config)
    refs = record["reference_candidate_tonnes"]
    if set(refs) != set(data.candidate_warehouses) or any(
        not isfinite(v) or v <= 0 or v * record["K"] != data.max_candidate_capacity[w]
        for w, v in refs.items()
    ) or record["availability_tonnes"] != availability(data, config):
        raise ValueError("S1-I reference capacities or availability bounds differ.")
    return copy.deepcopy(record)


def require_execution_withheld(data, config=None, solver=None):
    """Keep public leases scoped; admit the explicit scientific reference profile.

    The retained native entry validates the sealed case before engine import.
    Generic dispatch without a complete configuration remains withheld.
    """
    if is_s1i(data):
        from src.logic.s1q_public_admission import S1QPublicConfig, require_active

        if type(solver) is S1QPublicConfig and config is not None:
            require_active(data, config, solver)
            return
        from src.logic.model_config import SolverConfig
        from src.logic.native_effective import check_reference_config

        if type(solver) is SolverConfig and config is not None:
            check_reference_config(solver)
            return
        raise RuntimeError("S1-I native execution is withheld pending separate S1-Q admission.")


def initial_state():
    """A decision ledger, not a queue, claim, solver or scheduler launcher."""
    return _seal_state({
        "schema": SCHEMA + "-ledger", "source_sha256": source_identity(),
        "execution_authorized": False,
        "modes": {m: {"status": "active", "next_K": 1, "K_ref": None,
                      "baseline_input_sha256": None, "receipts": []}
                  for m in ("det", "sto")},
    })


def _seal_state(state):
    state = copy.deepcopy(state)
    state.pop("sha256", None)
    state["sha256"] = canonical_hash(state)
    return state


def next_K(state, mode):
    if mode not in {"det", "sto"} or state != _seal_state(state) or (
        state.get("source_sha256") != source_identity()
        or state.get("execution_authorized") is not False
    ):
        raise ValueError("S1-I ledger integrity/source differs.")
    item = state["modes"][mode]
    return item["next_K"] if item["status"] == "active" else None


def record_result(state, data, config, result, *, revalidate=True):
    """Validate supplied vectors, or reuse the immediate native-entry validation."""
    from src.logic.native_effective import (
        finish_effective_result,
        prepare_effective_native,
        reference_solver_config,
    )

    case = verify_case(data, config)
    if case is None or case["profile"] != "P0" or next_K(state, config.mode) != case["K"]:
        raise ValueError("Return is not the next active S1-I/P0 case; no repeated start.")
    if result.metadata.get("mvp3_s1i_input_sha256") != case["input_sha256"]:
        raise ValueError("Return is not bound to this S1-I case.")
    baseline = state["modes"][config.mode]["baseline_input_sha256"]
    if baseline is not None and baseline != case["source_input_sha256"]:
        raise ValueError("S1-I baseline changed within the K sequence.")
    if revalidate:
        context = prepare_effective_native(data, config, reference_solver_config())
        finish_effective_result(context, result)
    elif (
        result.metadata.get("mvp3_s1i_source_sha256") != case["source_sha256"]
        or result.metadata.get("effective_input_sha256")
        != data.metadata["effective_baseline"]["input_sha256"]
        or "effective_validation" not in result.metadata
        or "effective_dense_coverage" not in result.metadata
    ):
        raise ValueError("A matching native-entry validation is required for reuse.")
    validation = result.metadata["effective_validation"]
    satisfactory = (
        result.status in {"optimal", "feasible", "time_limit"} and result.has_solution
        and validation["status"] == "accepted"
        and validation.get("s1i_zero_penalties", {}).get("satisfactory") is True
    )
    updated = copy.deepcopy(state)
    item = updated["modes"][config.mode]
    item["baseline_input_sha256"] = case["source_input_sha256"]
    item["receipts"].append({
        "K": case["K"], "input_sha256": case["input_sha256"],
        "validation_sha256": canonical_hash(validation), "status": result.status,
        "satisfactory": satisfactory,
    })
    operational = result.metadata.get("gurobi_status_name") in {
        "MEM_LIMIT", "NUMERIC", "INTERRUPTED", "LOADED", "INF_OR_UNBD", "UNBOUNDED",
    }
    if operational:
        item.update(status="held", next_K=None)
    elif satisfactory:
        item.update(status="satisfied", next_K=None, K_ref=case["K"])
    elif result.status not in {"optimal", "feasible", "time_limit", "infeasible"} or (
        result.has_solution and validation["status"] != "accepted"
    ) or (result.status == "infeasible" and (
        result.metadata.get("gurobi_status_code") != 3
        or result.metadata.get("gurobi_status_name") != "INFEASIBLE"
    )) or (result.status in {"optimal", "feasible"} and not result.has_solution
    ):
        item.update(status="held", next_K=None)
    elif case["K"] == 6:
        item.update(status="exhausted", next_K=None)
    else:
        item["next_K"] += 1
    return _seal_state(updated)
