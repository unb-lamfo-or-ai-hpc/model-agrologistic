"""Two-stage stochastic extensive-form model for native gurobipy.

Investment variables are shared across scenarios, enforcing nonanticipativity
by construction. Flow, stock and feasibility slacks are scenario-dependent.
Operating costs and violation scores are probability-weighted; first-stage
investment is charged once. Scenario projections retain the frozen graph and
penalty contract rather than selecting a new network for each realization.
"""

from __future__ import annotations

from time import perf_counter
from types import SimpleNamespace
from typing import Any

from src.logic.mathematical_contract import prepare_model_data
from src.logic.model_config import ModelConfig, SolverConfig
from src.logic.model_data import ModelData
from src.logic.model_lifecycle import managed_model_solve, own_model
from src.logic.native_effective import (
    attach_native_policies,
    audit_reference_parameters,
    check_native_embedding,
    finish_effective_result,
    prepare_effective_native,
)
from src.logic.native_public_controls import check_native_environment
from src.logic.optimization import OptimizationResult, scalar_mip_gap
from src.logic.optimization_gurobipy import (
    DEFAULT_PENALTY,
    VALUE_TOL,
    _active_warehouse_expr,
    _apply_solver_parameters,
    _effective_reception_capacity_expr,
    _effective_shipping_capacity_expr,
    _effective_static_capacity_expr,
    _expression_value,
    _finite_attribute,
    _gurobi_status_name,
    _import_gurobi,
    _infeasibility_metadata,
    _map_gurobi_status,
    _optimize_scalar,
    _origin_to_customer_unit_cost,
    _origin_to_warehouse_unit_cost,
    _value,
    _warehouse_to_customer_unit_cost,
    _warehouse_to_warehouse_unit_cost,
)
from src.logic.resource_telemetry import event, phase
from src.logic.route_filtering import select_routes


@managed_model_solve
def solve_stochastic_model_gurobipy(
    data: ModelData,
    model_config: ModelConfig,
    solver_config: SolverConfig,
    *,
    native_phase_hook: Any = None,
    effective_context: Any = None,
    native_environment: Any = None,
) -> OptimizationResult:
    """Solve the risk-neutral two-stage extensive form."""

    check_native_environment(solver_config, native_environment)
    if effective_context is None:
        effective_context = prepare_effective_native(data, model_config, solver_config)
    else:
        check_native_embedding(effective_context, data, model_config, solver_config)
    from src.logic.mvp3_s1i import require_execution_withheld

    require_execution_withheld(
        effective_context.data if effective_context is not None else data,
        effective_context.config if effective_context is not None else model_config,
        solver_config,
    )
    gp, GRB = _import_gurobi()
    started_at = perf_counter()

    data = prepare_model_data(data, model_config)

    model = create_native_model(gp, native_environment)
    _apply_solver_parameters(model, solver_config)

    parameter_audit = (
        audit_reference_parameters(model, gp, solver_config)
        if effective_context is not None else None
    )
    built = populate_native_model(
        gp, GRB, model, data, model_config, solver_config,
        effective_context=effective_context,
    )
    od_keys = built.od_keys
    dc_keys = built.dc_keys
    oc_keys = built.oc_keys
    dd_keys = built.dd_keys
    inventory_keys = built.inventory_keys
    unmet_keys = built.unmet_keys
    emergency_keys = built.emergency_keys
    open_candidate = built.open_candidate
    candidate_capacity = built.candidate_capacity
    expand_warehouse = built.expand_warehouse
    expand_capacity = built.expand_capacity
    bulkify_warehouse = built.bulkify_warehouse
    bulk_capacity = built.bulk_capacity
    flow_od = built.flow_od
    flow_dc = built.flow_dc
    flow_oc = built.flow_oc
    flow_dd = built.flow_dd
    inventory = built.inventory
    unmet_demand = built.unmet_demand
    emergency_static_capacity = built.emergency_static_capacity
    emergency_reception_capacity = built.emergency_reception_capacity
    emergency_shipping_capacity = built.emergency_shipping_capacity
    investment_costs = built.investment_costs
    scenario_costs = built.scenario_costs
    expected_costs = built.expected_costs
    del built

    if solver_config.compact_python_indices:
        phase("python_index_compaction")
        released_entries = sum(
            len(keys)
            for keys in (
                od_keys,
                dc_keys,
                oc_keys,
                dd_keys,
                inventory_keys,
                unmet_keys,
                emergency_keys,
            )
        )
        del od_keys, dc_keys, oc_keys, dd_keys, inventory_keys, unmet_keys, emergency_keys
        for mapping in (
            flow_od,
            flow_dc,
            flow_oc,
            flow_dd,
            inventory,
            unmet_demand,
            emergency_static_capacity,
            emergency_reception_capacity,
        ):
            mapping.clean()
        if emergency_shipping_capacity is not None:
            emergency_shipping_capacity.clean()
        event("python_index_compaction", python_index_entries=released_entries)
        phase("model_build_complete")

    model_build_seconds = perf_counter() - started_at
    optimization_started_at = perf_counter()
    scalar_progress = _optimize_scalar(model, GRB, native_phase_hook=native_phase_hook)
    optimization_seconds = perf_counter() - optimization_started_at
    runtime_seconds = perf_counter() - started_at
    status = _map_gurobi_status(model, GRB)

    common_metadata = {
        "mathematical_contract": data.metadata.get("mathematical_contract", {}),
        "gurobi_status_code": model.Status,
        "gurobi_status_name": _gurobi_status_name(model, GRB),
        "solution_count": model.SolCount,
        **scalar_progress,
        "gurobi_native_gap": _finite_attribute(model, "MIPGap"),
        "solver_peak_memory_decimal_gb": _finite_attribute(model, "MaxMemUsed"),
        "work_units": _finite_attribute(model, "Work"),
        "iteration_count": _finite_attribute(model, "IterCount"),
        "node_count": _finite_attribute(model, "NodeCount"),
        "timings": {
            "model_build_seconds": model_build_seconds,
            "optimization_seconds": optimization_seconds,
        },
        "formulation": "two_stage_extensive_form",
        "scenario_probabilities": dict(data.scenario_prob),
        "first_stage_decisions": [
            "open_candidate",
            "candidate_capacity",
            "expand_warehouse",
            "expand_capacity",
            "bulkify_warehouse",
            "bulk_capacity",
        ],
        "objective_policy": model_config.objective_policy,
        "objective_name": "penalized_cost",
        "objective_bound": _finite_attribute(model, "ObjBound"),
        "matrix": {
            "variables": int(model.NumVars),
            "constraints": int(model.NumConstrs),
            "nonzeros": int(model.NumNZs),
        },
        **_infeasibility_metadata(model, GRB, solver_config),
    }
    if effective_context is not None:
        common_metadata["effective_native_parameters"] = parameter_audit
        if effective_context.s1i is not None:
            common_metadata["mvp3_s1i_input_sha256"] = effective_context.s1i["input_sha256"]
            common_metadata["mvp3_s1i_source_sha256"] = effective_context.s1i["source_sha256"]
    if model.SolCount == 0:
        result = OptimizationResult(
            status=status,
            solver_backend="gurobipy",
            solver_name=solver_config.solver_name,
            model_mode=model_config.mode,
            runtime_seconds=runtime_seconds,
            metadata=common_metadata,
        )
        if effective_context is not None and effective_context.config.mode == "sto":
            finish_effective_result(effective_context, result)
        return result

    extraction_started = perf_counter()
    phase("result_extraction")
    result = _extract_stochastic_result(
        data=data,
        model_config=model_config,
        solver_config=solver_config,
        model=model,
        GRB=GRB,
        status=status,
        runtime_seconds=runtime_seconds,
        flow_od=flow_od,
        flow_dc=flow_dc,
        flow_oc=flow_oc,
        flow_dd=flow_dd,
        inventory=inventory,
        unmet_demand=unmet_demand,
        emergency_static_capacity=emergency_static_capacity,
        emergency_reception_capacity=emergency_reception_capacity,
        open_candidate=open_candidate,
        candidate_capacity=candidate_capacity,
        expand_warehouse=expand_warehouse,
        expand_capacity=expand_capacity,
        bulkify_warehouse=bulkify_warehouse,
        bulk_capacity=bulk_capacity,
        investment_costs=investment_costs,
        expected_costs=expected_costs,
        scenario_costs=scenario_costs,
        metadata=common_metadata,
        emergency_shipping_capacity=emergency_shipping_capacity,
    )
    result.metadata["timings"]["result_extraction_seconds"] = perf_counter() - extraction_started
    result.metadata["timings"]["solver_reported_runtime_seconds"] = float(model.Runtime)
    if effective_context is not None and effective_context.config.mode == "sto":
        finish_effective_result(effective_context, result)
    return result


def create_native_model(gp, environment=None):
    """Keep default historical ownership; accept an explicitly owned public-test environment."""
    options = {"env": environment} if environment is not None else {}
    model = gp.Model("model_agrologistic_stochastic_extensive_form", **options)
    return own_model(model, "gurobipy")


def populate_native_model(gp, GRB, model, data, model_config, solver_config, *,
                          effective_context=None):
    """Populate the retained native formulation without optimizing or opening a model.

    The caller owns the model. Symbolic local controls exercise this exact
    construction function without loading Gurobi or replacing its equations.
    """
    if effective_context is not None:
        check_native_embedding(effective_context, data, model_config, solver_config)
    elif "effective_baseline" in data.metadata:
        raise ValueError("Sealed effective data require a verified native context.")
    from src.logic.mvp3_s1i import is_s1i

    s1i = effective_context.s1i if effective_context is not None else None
    if is_s1i(data) and s1i is None:
        raise ValueError("S1-I construction requires a verified native extension context.")
    scenarios = list(data.scenarios)
    routes = select_routes(data, model_config)
    od_keys = [
        (scenario, origin, warehouse, product, period)
        for scenario in scenarios
        for origin, warehouse, product in sorted(routes.od)
        for period in data.periods
    ]
    dc_keys = [
        (scenario, warehouse, customer, product, period)
        for scenario in scenarios
        for warehouse, customer, product in sorted(routes.dc)
        for period in data.periods
    ]
    oc_keys = [
        (scenario, origin, customer, product, period)
        for scenario in scenarios
        for origin, customer, product in sorted(routes.oc)
        for period in data.periods
        if model_config.use_direct_origin_customer
    ]
    dd_keys = [
        (scenario, warehouse_from, warehouse_to, product, period)
        for scenario in scenarios
        for warehouse_from, warehouse_to, product in sorted(routes.dd)
        for period in data.periods
        if model_config.use_warehouse_transshipment
    ]
    inventory_keys = [
        (scenario, warehouse, product, period)
        for scenario in scenarios
        for warehouse in data.warehouses
        for product in data.products
        for period in data.periods
    ]
    unmet_keys = [
        (scenario, customer, product, period)
        for scenario in scenarios
        for customer in data.domestic_customers
        for product in data.products
        for period in data.periods
    ]
    emergency_keys = [
        (scenario, warehouse, period)
        for scenario in scenarios
        for warehouse in data.warehouses
        for period in data.periods
    ]

    candidate_warehouses = list(data.candidate_warehouses)
    expansion_warehouses = [
        warehouse
        for warehouse in data.warehouses
        if model_config.allow_capacity_expansion
        and data.max_expand_capacity.get(warehouse, 0.0) > 0.0
    ]
    bulkification_warehouses = [
        warehouse
        for warehouse in data.bulk_eligible_warehouses
        if model_config.allow_bulkification
        and warehouse in data.warehouses
        and data.max_bulk_capacity.get(warehouse, 0.0) > 0.0
    ]

    # First-stage variables: one decision shared by every scenario.
    open_candidate = model.addVars(candidate_warehouses, vtype=GRB.BINARY, name="open_candidate")
    candidate_capacity = model.addVars(
        candidate_warehouses,
        lb=0.0,
        vtype=GRB.CONTINUOUS,
        name="candidate_capacity",
    )
    expand_warehouse = model.addVars(
        expansion_warehouses, vtype=GRB.BINARY, name="expand_warehouse"
    )
    expand_capacity = model.addVars(
        expansion_warehouses,
        lb=0.0,
        vtype=GRB.CONTINUOUS,
        name="expand_capacity",
    )
    bulkify_warehouse = model.addVars(
        bulkification_warehouses, vtype=GRB.BINARY, name="bulkify_warehouse"
    )
    bulk_capacity = model.addVars(
        bulkification_warehouses,
        lb=0.0,
        vtype=GRB.CONTINUOUS,
        name="bulk_capacity",
    )

    # Second-stage variables: independent recourse for each scenario.
    flow_od = model.addVars(od_keys, lb=0.0, vtype=GRB.CONTINUOUS, name="flow_od")
    flow_dc = model.addVars(dc_keys, lb=0.0, vtype=GRB.CONTINUOUS, name="flow_dc")
    flow_oc = model.addVars(oc_keys, lb=0.0, vtype=GRB.CONTINUOUS, name="flow_oc")
    flow_dd = model.addVars(dd_keys, lb=0.0, vtype=GRB.CONTINUOUS, name="flow_dd")
    inventory = model.addVars(inventory_keys, lb=0.0, vtype=GRB.CONTINUOUS, name="inventory")
    unmet_demand = model.addVars(
        unmet_keys,
        lb=0.0,
        ub=GRB.INFINITY if model_config.allow_unmet_domestic_demand else 0.0,
        vtype=GRB.CONTINUOUS,
        name="unmet_demand",
    )
    emergency_static_capacity = model.addVars(
        emergency_keys,
        lb=0.0,
        ub=({key: s1i["availability_tonnes"][key[0]][key[2]] for key in emergency_keys}
            if s1i is not None else
            GRB.INFINITY if model_config.allow_emergency_static_capacity else 0.0),
        vtype=GRB.CONTINUOUS,
        name="emergency_static_capacity",
    )
    emergency_reception_capacity = model.addVars(
        emergency_keys,
        lb=0.0,
        ub=({key: s1i["availability_tonnes"][key[0]][key[2]] for key in emergency_keys}
            if s1i is not None else
            GRB.INFINITY if model_config.allow_emergency_reception_capacity else 0.0),
        vtype=GRB.CONTINUOUS,
        name="emergency_reception_capacity",
    )
    emergency_shipping_capacity = None
    if s1i is not None:
        emergency_shipping_capacity = model.addVars(
            emergency_keys, lb=0.0, vtype=GRB.CONTINUOUS,
            ub={key: s1i["availability_tonnes"][key[0]][key[2]] for key in emergency_keys},
            name="emergency_shipping_capacity",
        )

    investment_costs = _build_investment_costs(
        gp=gp,
        data=data,
        model_config=model_config,
        candidate_warehouses=candidate_warehouses,
        expansion_warehouses=expansion_warehouses,
        bulkification_warehouses=bulkification_warehouses,
        open_candidate=open_candidate,
        candidate_capacity=candidate_capacity,
        expand_warehouse=expand_warehouse,
        expand_capacity=expand_capacity,
        bulkify_warehouse=bulkify_warehouse,
        bulk_capacity=bulk_capacity,
    )
    scenario_costs = _build_scenario_costs(
        gp=gp,
        data=data,
        model_config=model_config,
        scenarios=scenarios,
        od_keys=od_keys,
        dc_keys=dc_keys,
        oc_keys=oc_keys,
        dd_keys=dd_keys,
        inventory_keys=inventory_keys,
        unmet_keys=unmet_keys,
        emergency_keys=emergency_keys,
        flow_od=flow_od,
        flow_dc=flow_dc,
        flow_oc=flow_oc,
        flow_dd=flow_dd,
        inventory=inventory,
        unmet_demand=unmet_demand,
        emergency_static_capacity=emergency_static_capacity,
        emergency_reception_capacity=emergency_reception_capacity,
        emergency_shipping_capacity=emergency_shipping_capacity,
        shipping_penalty=s1i["shipping_penalty_BRL_t"] if s1i is not None else None,
    )
    expected_costs = {
        component: gp.quicksum(
            data.scenario_prob[scenario] * scenario_costs[scenario][component]
            for scenario in scenarios
        )
        for component in next(iter(scenario_costs.values()))
    }
    penalized_cost = gp.quicksum(investment_costs.values()) + gp.quicksum(expected_costs.values())
    model.setObjective(penalized_cost, GRB.MINIMIZE)

    _add_first_stage_constraints(
        model=model,
        data=data,
        model_config=model_config,
        candidate_warehouses=candidate_warehouses,
        expansion_warehouses=expansion_warehouses,
        bulkification_warehouses=bulkification_warehouses,
        open_candidate=open_candidate,
        candidate_capacity=candidate_capacity,
        expand_warehouse=expand_warehouse,
        expand_capacity=expand_capacity,
        bulkify_warehouse=bulkify_warehouse,
        bulk_capacity=bulk_capacity,
    )

    for scenario in scenarios:
        _add_scenario_constraints(
            gp=gp,
            model=model,
            data=data,
            model_config=model_config,
            scenario=scenario,
            flow_od=flow_od,
            flow_dc=flow_dc,
            flow_oc=flow_oc,
            flow_dd=flow_dd,
            inventory=inventory,
            unmet_demand=unmet_demand,
            emergency_static_capacity=emergency_static_capacity,
            emergency_reception_capacity=emergency_reception_capacity,
            open_candidate=open_candidate,
            candidate_capacity=candidate_capacity,
            expand_capacity=expand_capacity,
            bulk_capacity=bulk_capacity,
            emergency_shipping_capacity=emergency_shipping_capacity,
        )

    if s1i is not None:
        for scenario, warehouse, period in emergency_keys:
            if warehouse not in s1i["reference_candidate_tonnes"]:
                continue
            factor = (s1i["availability_tonnes"][scenario][period]
                      / s1i["reference_candidate_tonnes"][warehouse])
            for kind, variables in (
                ("static", emergency_static_capacity),
                ("reception", emergency_reception_capacity),
                ("shipping", emergency_shipping_capacity),
            ):
                model.addConstr(
                    variables[scenario, warehouse, period]
                    <= factor * candidate_capacity[warehouse],
                    name=f"s1i_candidate_{kind}[{scenario},{warehouse},{period}]",
                )

    if effective_context is not None:
        attach_native_policies(
            model, gp, effective_context, unmet=unmet_demand, exports=flow_dc,
        )
    return SimpleNamespace(
        od_keys=od_keys,
        dc_keys=dc_keys,
        oc_keys=oc_keys,
        dd_keys=dd_keys,
        inventory_keys=inventory_keys,
        unmet_keys=unmet_keys,
        emergency_keys=emergency_keys,
        open_candidate=open_candidate,
        candidate_capacity=candidate_capacity,
        expand_warehouse=expand_warehouse,
        expand_capacity=expand_capacity,
        bulkify_warehouse=bulkify_warehouse,
        bulk_capacity=bulk_capacity,
        flow_od=flow_od,
        flow_dc=flow_dc,
        flow_oc=flow_oc,
        flow_dd=flow_dd,
        inventory=inventory,
        unmet_demand=unmet_demand,
        emergency_static_capacity=emergency_static_capacity,
        emergency_reception_capacity=emergency_reception_capacity,
        emergency_shipping_capacity=emergency_shipping_capacity,
        investment_costs=investment_costs,
        scenario_costs=scenario_costs,
        expected_costs=expected_costs,
    )


def _build_investment_costs(
    *,
    gp: Any,
    data: ModelData,
    model_config: ModelConfig,
    candidate_warehouses: list[str],
    expansion_warehouses: list[str],
    bulkification_warehouses: list[str],
    open_candidate: Any,
    candidate_capacity: Any,
    expand_warehouse: Any,
    expand_capacity: Any,
    bulkify_warehouse: Any,
    bulk_capacity: Any,
) -> dict[str, Any]:
    return {
        "opening": gp.quicksum(
            open_candidate[w] * data.opening_fixed_cost.get(w, 0.0) for w in candidate_warehouses
        ),
        "candidate_capacity": (
            gp.quicksum(
                candidate_capacity[w] * data.candidate_capacity_cost.get(w, 0.0)
                for w in candidate_warehouses
            )
            if model_config.candidate_capacity_mode == "scalable"
            else 0.0
        ),
        "expansion_fixed": gp.quicksum(
            expand_warehouse[w] * data.expand_fixed_cost.get(w, 0.0) for w in expansion_warehouses
        ),
        "expansion_variable": gp.quicksum(
            expand_capacity[w] * data.expand_variable_cost.get(w, 0.0) for w in expansion_warehouses
        ),
        "bulkification_fixed": gp.quicksum(
            bulkify_warehouse[w] * data.bulk_fixed_cost.get(w, 0.0)
            for w in bulkification_warehouses
        ),
        "bulkification_variable": gp.quicksum(
            bulk_capacity[w] * data.bulk_variable_cost.get(w, 0.0) for w in bulkification_warehouses
        ),
    }


def _build_scenario_costs(
    *,
    gp: Any,
    data: ModelData,
    model_config: ModelConfig,
    scenarios: list[str],
    od_keys: list[tuple[str, ...]],
    dc_keys: list[tuple[str, ...]],
    oc_keys: list[tuple[str, ...]],
    dd_keys: list[tuple[str, ...]],
    inventory_keys: list[tuple[str, ...]],
    unmet_keys: list[tuple[str, ...]],
    emergency_keys: list[tuple[str, ...]],
    flow_od: Any,
    flow_dc: Any,
    flow_oc: Any,
    flow_dd: Any,
    inventory: Any,
    unmet_demand: Any,
    emergency_static_capacity: Any,
    emergency_reception_capacity: Any,
    emergency_shipping_capacity: Any = None,
    shipping_penalty: float | None = None,
) -> dict[str, dict[str, Any]]:
    result: dict[str, dict[str, Any]] = {}
    for scenario in scenarios:
        result[scenario] = {
            "transport_od": gp.quicksum(
                flow_od[key] * _origin_to_warehouse_unit_cost(data, key[1], key[2], key[3])
                for key in od_keys
                if key[0] == scenario
            ),
            "transport_dc": gp.quicksum(
                flow_dc[key] * _warehouse_to_customer_unit_cost(data, key[1], key[2], key[3])
                for key in dc_keys
                if key[0] == scenario
            ),
            "transport_oc": gp.quicksum(
                flow_oc[key] * _origin_to_customer_unit_cost(data, key[1], key[2], key[3])
                for key in oc_keys
                if key[0] == scenario
            ),
            "transport_dd": gp.quicksum(
                flow_dd[key]
                * _warehouse_to_warehouse_unit_cost(
                    data=data,
                    warehouse_from=key[1],
                    warehouse_to=key[2],
                    product=key[3],
                    model_config=model_config,
                )
                for key in dd_keys
                if key[0] == scenario
            ),
            "storage": gp.quicksum(
                inventory[key] * data.storage_tariff.get((key[1], key[2]), 0.0)
                for key in inventory_keys
                if key[0] == scenario
            ),
            "unmet_demand": gp.quicksum(
                unmet_demand[key] * data.unmet_demand_penalty.get((key[1], key[2]), DEFAULT_PENALTY)
                for key in unmet_keys
                if key[0] == scenario
            ),
            "emergency_static": gp.quicksum(
                emergency_static_capacity[key]
                * data.emergency_static_capacity_penalty.get(key[1], DEFAULT_PENALTY)
                for key in emergency_keys
                if key[0] == scenario
            ),
            "emergency_reception": gp.quicksum(
                emergency_reception_capacity[key]
                * data.emergency_reception_capacity_penalty.get(key[1], DEFAULT_PENALTY)
                for key in emergency_keys
                if key[0] == scenario
            ),
        }
        if emergency_shipping_capacity is not None:
            if shipping_penalty is None:
                raise ValueError("S1-I shipping penalty must be explicit.")
            result[scenario]["emergency_shipping"] = gp.quicksum(
                emergency_shipping_capacity[key] * shipping_penalty
                for key in emergency_keys if key[0] == scenario
            )
    return result


def _add_first_stage_constraints(
    *,
    model: Any,
    data: ModelData,
    model_config: ModelConfig,
    candidate_warehouses: list[str],
    expansion_warehouses: list[str],
    bulkification_warehouses: list[str],
    open_candidate: Any,
    candidate_capacity: Any,
    expand_warehouse: Any,
    expand_capacity: Any,
    bulkify_warehouse: Any,
    bulk_capacity: Any,
) -> None:
    for warehouse in candidate_warehouses:
        maximum = data.max_candidate_capacity.get(warehouse, 0.0)
        if model_config.candidate_capacity_mode == "fixed":
            model.addConstr(
                candidate_capacity[warehouse] == maximum * open_candidate[warehouse],
                name=f"candidate_fixed_capacity[{warehouse}]",
            )
        else:
            model.addConstr(
                candidate_capacity[warehouse] <= maximum * open_candidate[warehouse],
                name=f"candidate_scalable_capacity[{warehouse}]",
            )

    for warehouse in expansion_warehouses:
        active = _active_warehouse_expr(data, open_candidate, warehouse)
        model.addConstr(
            expand_capacity[warehouse]
            <= data.max_expand_capacity[warehouse] * expand_warehouse[warehouse],
            name=f"expansion_capacity[{warehouse}]",
        )
        model.addConstr(
            expand_warehouse[warehouse] <= active,
            name=f"expansion_only_if_active[{warehouse}]",
        )

    for warehouse in bulkification_warehouses:
        active = _active_warehouse_expr(data, open_candidate, warehouse)
        model.addConstr(
            bulk_capacity[warehouse]
            <= data.max_bulk_capacity[warehouse] * bulkify_warehouse[warehouse],
            name=f"bulkification_capacity[{warehouse}]",
        )
        model.addConstr(
            bulkify_warehouse[warehouse] <= active,
            name=f"bulkification_only_if_active[{warehouse}]",
        )

    for warehouse in sorted(set(expansion_warehouses) & set(bulkification_warehouses)):
        active = _active_warehouse_expr(data, open_candidate, warehouse)
        model.addConstr(
            expand_warehouse[warehouse] + bulkify_warehouse[warehouse] <= active,
            name=f"expansion_bulkification_exclusion[{warehouse}]",
        )


def _add_scenario_constraints(
    *,
    gp: Any,
    model: Any,
    data: ModelData,
    model_config: ModelConfig,
    scenario: str,
    flow_od: Any,
    flow_dc: Any,
    flow_oc: Any,
    flow_dd: Any,
    inventory: Any,
    unmet_demand: Any,
    emergency_static_capacity: Any,
    emergency_reception_capacity: Any,
    open_candidate: Any,
    candidate_capacity: Any,
    expand_capacity: Any,
    bulk_capacity: Any,
    emergency_shipping_capacity: Any = None,
) -> None:
    for origin in data.origins:
        for product in data.products:
            for period in data.periods:
                model.addConstr(
                    flow_od.sum(scenario, origin, "*", product, period)
                    + flow_oc.sum(scenario, origin, "*", product, period)
                    == data.supply_s[scenario, origin, product, period],
                    name=f"supply_balance[{scenario},{origin},{product},{period}]",
                )

    for warehouse in data.warehouses:
        for product in data.products:
            for period_index, period in enumerate(data.periods):
                previous = (
                    data.initial_inventory.get((warehouse, product), 0.0)
                    if period_index == 0
                    else inventory[
                        scenario,
                        warehouse,
                        product,
                        data.periods[period_index - 1],
                    ]
                )
                inflow = flow_od.sum(scenario, "*", warehouse, product, period) + flow_dd.sum(
                    scenario, "*", warehouse, product, period
                )
                outflow = flow_dc.sum(scenario, warehouse, "*", product, period) + flow_dd.sum(
                    scenario, warehouse, "*", product, period
                )
                model.addConstr(
                    inventory[scenario, warehouse, product, period] == previous + inflow - outflow,
                    name=f"inventory_balance[{scenario},{warehouse},{product},{period}]",
                )

    for customer in data.domestic_customers:
        for product in data.products:
            for period in data.periods:
                model.addConstr(
                    flow_dc.sum(scenario, "*", customer, product, period)
                    + flow_oc.sum(scenario, "*", customer, product, period)
                    + unmet_demand[scenario, customer, product, period]
                    == data.demand_dom_s[scenario, customer, product, period],
                    name=f"domestic_demand[{scenario},{customer},{product},{period}]",
                )

    for customer in data.export_customers:
        for product in data.products:
            for period in data.periods:
                model.addConstr(
                    flow_dc.sum(scenario, "*", customer, product, period)
                    + flow_oc.sum(scenario, "*", customer, product, period)
                    <= data.demand_exp_s[scenario, customer, product, period],
                    name=f"export_upper_bound[{scenario},{customer},{product},{period}]",
                )

    for warehouse in data.warehouses:
        for period in data.periods:
            static_capacity = _effective_static_capacity_expr(
                data,
                model_config,
                candidate_capacity,
                expand_capacity,
                bulk_capacity,
                warehouse,
            )
            model.addConstr(
                gp.quicksum(
                    inventory[scenario, warehouse, product, period] for product in data.products
                )
                <= static_capacity + emergency_static_capacity[scenario, warehouse, period],
                name=f"static_capacity[{scenario},{warehouse},{period}]",
            )

            reception_capacity = _effective_reception_capacity_expr(
                data,
                model_config,
                candidate_capacity,
                expand_capacity,
                bulk_capacity,
                warehouse,
                period,
            )
            model.addConstr(
                gp.quicksum(
                    flow_od.sum(scenario, "*", warehouse, product, period)
                    + flow_dd.sum(scenario, "*", warehouse, product, period)
                    for product in data.products
                )
                <= reception_capacity + emergency_reception_capacity[scenario, warehouse, period],
                name=f"reception_capacity[{scenario},{warehouse},{period}]",
            )

            shipping_capacity = _effective_shipping_capacity_expr(
                data,
                model_config,
                candidate_capacity,
                expand_capacity,
                bulk_capacity,
                warehouse,
                period,
            )
            model.addConstr(
                gp.quicksum(
                    flow_dc.sum(scenario, warehouse, "*", product, period)
                    + flow_dd.sum(scenario, warehouse, "*", product, period)
                    for product in data.products
                )
                <= shipping_capacity + (
                    emergency_shipping_capacity[scenario, warehouse, period]
                    if emergency_shipping_capacity is not None else 0.0
                ),
                name=f"shipping_capacity[{scenario},{warehouse},{period}]",
            )

            if warehouse in data.candidate_warehouses:
                if emergency_shipping_capacity is not None:
                    model.addGenConstrIndicator(
                        open_candidate[warehouse], False,
                        emergency_shipping_capacity[scenario, warehouse, period] == 0.0,
                        name=f"emergency_shipping_only_if_active[{scenario},{warehouse},{period}]",
                    )
                model.addGenConstrIndicator(
                    open_candidate[warehouse],
                    False,
                    emergency_static_capacity[scenario, warehouse, period] == 0.0,
                    name=(f"emergency_static_only_if_active[{scenario},{warehouse},{period}]"),
                )
                model.addGenConstrIndicator(
                    open_candidate[warehouse],
                    False,
                    emergency_reception_capacity[scenario, warehouse, period] == 0.0,
                    name=(f"emergency_reception_only_if_active[{scenario},{warehouse},{period}]"),
                )


def _scenario_period_big_m(data: ModelData, scenario: str, period: str) -> float:
    """Return a safe per-period bound for scenario throughput slacks."""

    supply = sum(
        data.supply_s[scenario, origin, product, period]
        for origin in data.origins
        for product in data.products
    )
    demand = sum(
        data.demand_dom_s[scenario, customer, product, period]
        for customer in data.domestic_customers
        for product in data.products
    )
    initial = sum(
        data.initial_inventory.get((warehouse, product), 0.0)
        for warehouse in data.warehouses
        for product in data.products
    )
    return max(1.0, supply + initial, demand)


def _scenario_cumulative_inventory_big_m(
    data: ModelData,
    scenario: str,
    period: str,
) -> float:
    """Return the scenario inventory bound accumulated through ``period``."""

    period_index = data.periods.index(period)
    elapsed_periods = data.periods[: period_index + 1]
    cumulative_supply = sum(
        data.supply_s[scenario, origin, product, elapsed_period]
        for origin in data.origins
        for product in data.products
        for elapsed_period in elapsed_periods
    )
    initial = sum(
        data.initial_inventory.get((warehouse, product), 0.0)
        for warehouse in data.warehouses
        for product in data.products
    )
    return max(1.0, cumulative_supply + initial)


def _extract_stochastic_result(
    *,
    data: ModelData,
    model_config: ModelConfig,
    solver_config: SolverConfig,
    model: Any,
    GRB: Any,
    status: str,
    runtime_seconds: float,
    flow_od: Any,
    flow_dc: Any,
    flow_oc: Any,
    flow_dd: Any,
    inventory: Any,
    unmet_demand: Any,
    emergency_static_capacity: Any,
    emergency_reception_capacity: Any,
    open_candidate: Any,
    candidate_capacity: Any,
    expand_warehouse: Any,
    expand_capacity: Any,
    bulkify_warehouse: Any,
    bulk_capacity: Any,
    investment_costs: dict[str, Any],
    expected_costs: dict[str, Any],
    scenario_costs: dict[str, dict[str, Any]],
    metadata: dict[str, Any],
    emergency_shipping_capacity: Any = None,
) -> OptimizationResult:
    dense = "effective_baseline" in data.metadata
    flows: list[dict[str, Any]] = []
    for scenario, origin, warehouse, product, period in flow_od.keys():
        value = _value(flow_od[scenario, origin, warehouse, product, period])
        if dense or value > VALUE_TOL:
            flows.append(
                {
                    "scenario": scenario,
                    "route_type": "OD",
                    "origin": origin,
                    "warehouse": warehouse,
                    "customer": None,
                    "product": product,
                    "period": period,
                    "value": value,
                }
            )
    for scenario, warehouse, customer, product, period in flow_dc.keys():
        value = _value(flow_dc[scenario, warehouse, customer, product, period])
        if dense or value > VALUE_TOL:
            flows.append(
                {
                    "scenario": scenario,
                    "route_type": "DC",
                    "origin": None,
                    "warehouse": warehouse,
                    "customer": customer,
                    "customer_type": (
                        "export" if customer in data.export_customers else "domestic"
                    ),
                    "product": product,
                    "period": period,
                    "value": value,
                }
            )
    for scenario, origin, customer, product, period in flow_oc.keys():
        value = _value(flow_oc[scenario, origin, customer, product, period])
        if dense or value > VALUE_TOL:
            flows.append(
                {
                    "scenario": scenario,
                    "route_type": "OC",
                    "origin": origin,
                    "warehouse": None,
                    "customer": customer,
                    "customer_type": (
                        "export" if customer in data.export_customers else "domestic"
                    ),
                    "product": product,
                    "period": period,
                    "value": value,
                }
            )
    for scenario, warehouse_from, warehouse_to, product, period in flow_dd.keys():
        value = _value(flow_dd[scenario, warehouse_from, warehouse_to, product, period])
        if dense or value > VALUE_TOL:
            flows.append(
                {
                    "scenario": scenario,
                    "route_type": "DD",
                    "warehouse_from": warehouse_from,
                    "warehouse_to": warehouse_to,
                    "product": product,
                    "period": period,
                    "value": value,
                }
            )

    inventories = _extract_scenario_values(
        inventory,
        ("scenario", "warehouse", "product", "period"),
        dense=dense,
    )
    unmet_records = _extract_scenario_values(
        unmet_demand,
        ("scenario", "customer", "product", "period"),
        dense=dense,
    )
    emergency_records: list[dict[str, Any]] = []
    physical_variables = [
        ("static", emergency_static_capacity),
        ("reception", emergency_reception_capacity),
    ]
    if emergency_shipping_capacity is not None:
        physical_variables.append(("shipping", emergency_shipping_capacity))
        extension = data.metadata["mvp3_s1i"]
        metadata = {**metadata, "mvp3_s1i_input_sha256": extension["input_sha256"],
                    "mvp3_s1i_source_sha256": extension["source_sha256"]}
    for capacity_type, variables in physical_variables:
        for scenario, warehouse, period in variables.keys():
            value = _value(variables[scenario, warehouse, period])
            if dense or value > VALUE_TOL:
                emergency_records.append(
                    {
                        "scenario": scenario,
                        "warehouse": warehouse,
                        "period": period,
                        "capacity_type": capacity_type,
                        "value": value,
                    }
                )

    warehouse_decisions = _extract_warehouse_decisions(
        data=data,
        model_config=model_config,
        open_candidate=open_candidate,
        candidate_capacity=candidate_capacity,
        expand_warehouse=expand_warehouse,
        expand_capacity=expand_capacity,
        bulkify_warehouse=bulkify_warehouse,
        bulk_capacity=bulk_capacity,
    )
    cost_breakdown = {
        **{name: _expression_value(expr) for name, expr in investment_costs.items()},
        **{name: _expression_value(expr) for name, expr in expected_costs.items()},
    }
    scenario_metrics: dict[str, dict[str, float]] = {}
    for scenario in data.scenarios:
        scenario_metrics[scenario] = {
            "probability": data.scenario_prob[scenario],
            "operating_cost": sum(
                _expression_value(expr) for expr in scenario_costs[scenario].values()
            ),
            "total_flow": sum(
                record["value"] for record in flows if record["scenario"] == scenario
            ),
            "total_unmet_demand": sum(
                record["value"] for record in unmet_records if record["scenario"] == scenario
            ),
            "total_emergency_capacity": sum(
                record["value"] for record in emergency_records if record["scenario"] == scenario
            ),
        }
    expected_operating_cost = sum(
        data.scenario_prob[scenario] * values["operating_cost"]
        for scenario, values in scenario_metrics.items()
    )
    investment_cost = sum(_expression_value(expression) for expression in investment_costs.values())
    expected_unmet_quantity = sum(
        data.scenario_prob[record["scenario"]] * record["value"] for record in unmet_records
    )
    expected_emergency_quantity = sum(
        data.scenario_prob[record["scenario"]] * record["value"] for record in emergency_records
    )
    economic_cost = investment_cost + sum(
        value
        for name, value in cost_breakdown.items()
        if name not in investment_costs
        and name not in {"unmet_demand", "emergency_static", "emergency_reception",
                         "emergency_shipping"}
    )
    penalized_cost = sum(cost_breakdown.values())
    objective_values = {
        "expected_unmet_demand": expected_unmet_quantity,
        "expected_emergency_capacity": expected_emergency_quantity,
        "economic_cost": economic_cost,
        "penalized_cost": penalized_cost,
    }
    if emergency_shipping_capacity is not None:
        objective_values.pop("expected_emergency_capacity")
        for kind, _variables in physical_variables:
            name = f"emergency_{kind}_" + ("tonne_period" if kind == "static" else "tonnes")
            objective_values[f"expected_{name}"] = sum(
                data.scenario_prob[row["scenario"]] * row["value"]
                for row in emergency_records if row["capacity_type"] == kind
            )
            for scenario in data.scenarios:
                scenario_metrics[scenario][name] = sum(
                    row["value"] for row in emergency_records
                    if row["scenario"] == scenario and row["capacity_type"] == kind
                )
                scenario_metrics[scenario].pop("total_emergency_capacity", None)

    return OptimizationResult(
        status=status,
        objective_value=float(model.ObjVal),
        solver_backend="gurobipy",
        solver_name=solver_config.solver_name,
        model_mode=model_config.mode,
        runtime_seconds=runtime_seconds,
        mip_gap=scalar_mip_gap(float(model.ObjVal), metadata.get("objective_bound")),
        cost_breakdown=cost_breakdown,
        warehouse_decisions=warehouse_decisions,
        flows=flows,
        inventories=inventories,
        unmet_demand=unmet_records,
        emergency_capacity=emergency_records,
        metrics={
            "investment_cost": investment_cost,
            "expected_operating_cost": expected_operating_cost,
            "scenario_metrics": scenario_metrics,
            "objective_values": objective_values,
        },
        metadata={
            **metadata,
            "gurobi_objective_value": getattr(model, "ObjVal", None),
            "gurobi_objective_bound": getattr(model, "ObjBound", None),
            "candidate_capacity_mode": model_config.candidate_capacity_mode,
            "capacity_coupling_policy": model_config.capacity_coupling_policy,
            "interhub_factor": model_config.interhub_factor,
            "capacity_coupling_daily_factors": {
                "candidate_reception": model_config.candidate_reception_daily_factor,
                "candidate_shipping": model_config.candidate_shipping_daily_factor,
                "expansion_reception": model_config.expansion_reception_daily_factor,
                "expansion_shipping": model_config.expansion_shipping_daily_factor,
                "bulkification_reception": (model_config.bulkification_reception_daily_factor),
                "bulkification_shipping": (model_config.bulkification_shipping_daily_factor),
            },
            "second_stage_decisions": [
                "flow_od",
                "flow_dc",
                "flow_oc",
                "flow_dd",
                "inventory",
                "unmet_demand",
                "emergency_static_capacity",
                "emergency_reception_capacity",
                *(["emergency_shipping_capacity"]
                  if emergency_shipping_capacity is not None else []),
            ],
        },
    )


def _extract_scenario_values(
    variables: Any,
    fields: tuple[str, ...],
    *, dense: bool = False,
) -> list[dict[str, Any]]:
    records: list[dict[str, Any]] = []
    for key in variables.keys():
        value = _value(variables[key])
        if dense or value > VALUE_TOL:
            records.append({**dict(zip(fields, key, strict=False)), "value": value})
    return records


def _extract_warehouse_decisions(
    *,
    data: ModelData,
    model_config: ModelConfig,
    open_candidate: Any,
    candidate_capacity: Any,
    expand_warehouse: Any,
    expand_capacity: Any,
    bulkify_warehouse: Any,
    bulk_capacity: Any,
) -> list[dict[str, Any]]:
    decisions: list[dict[str, Any]] = []
    for warehouse in data.warehouses:
        if warehouse in data.candidate_warehouses:
            open_value = _value(open_candidate[warehouse])
            candidate_value = _value(candidate_capacity[warehouse])
        else:
            open_value = 1.0 if warehouse in data.existing_warehouses else 0.0
            candidate_value = 0.0
        expand_value = _value(expand_warehouse[warehouse]) if warehouse in expand_capacity else 0.0
        expansion_value = (
            _value(expand_capacity[warehouse]) if warehouse in expand_capacity else 0.0
        )
        bulkify_value = _value(bulkify_warehouse[warehouse]) if warehouse in bulk_capacity else 0.0
        bulk_value = _value(bulk_capacity[warehouse]) if warehouse in bulk_capacity else 0.0
        decisions.append(
            {
                "warehouse": warehouse,
                "is_existing": warehouse in data.existing_warehouses,
                "is_candidate": warehouse in data.candidate_warehouses,
                "open": open_value,
                "candidate_capacity": candidate_value,
                "expand": expand_value,
                "expansion_capacity": expansion_value,
                "bulkify": bulkify_value,
                "bulk_capacity": bulk_value,
                "static_capacity": data.static_capacity.get(warehouse, 0.0),
                "effective_static_capacity": (
                    data.static_capacity.get(warehouse, 0.0)
                    + candidate_value
                    + expansion_value
                    + (
                        bulk_value
                        if model_config.capacity_coupling_policy == "period_equivalent"
                        else 0.0
                    )
                ),
            }
        )
    return decisions
