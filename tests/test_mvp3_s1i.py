"""Symbolic construction and hand-assigned vectors only; no engine or solve."""

import copy
from dataclasses import asdict
from types import SimpleNamespace

import pyomo.environ as pyo
import pytest

from src.logic.effective_baseline import effective_projection, identity, seal, write_bundle
from src.logic.mvp3_s1i import (
    KEY,
    ZERO_TOLERANCE,
    initial_state,
    next_K,
    prepare_case,
    record_result,
    require_execution_withheld,
    verify_case,
)
from src.logic.native_effective import (
    dense_vector_coverage,
    finish_effective_result,
    prepare_effective_native,
    reference_solver_config,
)
from src.logic.optimization import OptimizationResult, project_deterministic_result
from src.logic.optimization_gurobipy_stochastic import (
    _extract_stochastic_result,
    populate_native_model,
)
from src.logic.solution_validation import validate_solution
from tests.test_native_effective import (
    GP,
    GRB,
    SymbolicNativeModel,
    Variables,
    coefficients,
    investment_data,
)


def fixture(mode="det", *, small_handling=False, change=None):
    data, cfg = investment_data(mode)
    for key in ("effective_baseline", "mathematical_contract", "_frozen_routes"):
        data.metadata.pop(key, None)
    data.unmet_demand_penalty = dict.fromkeys(data.unmet_demand_penalty, 90000)
    for name in ("emergency_static_capacity_penalty", "emergency_reception_capacity_penalty"):
        setattr(data, name, dict.fromkeys(data.warehouses, 45000))
    data.reception_capacity["W"] = 1 / 30 if small_handling else 1000
    data.shipping_capacity["W"] = 1 / 30 if small_handling else 1000
    if change is not None:
        change(data, cfg)
    return seal(effective_projection(data, cfg), cfg, {"scenario_id": "baseline"}), cfg


class S1ISymbolicModel(SymbolicNativeModel):
    def addVars(self, keys, *, vtype, name, lb=0, ub=float("inf")):
        if not isinstance(ub, dict):
            return super().addVars(keys, vtype=vtype, name=name, lb=lb, ub=ub)
        component = pyo.Var(list(keys), domain=pyo.NonNegativeReals, initialize=0,
                            bounds=lambda _m, *index: (lb, ub[index]))
        self.symbolic.add_component(name, component)
        self.variables[name] = Variables(component.items())
        return self.variables[name]


def construct(data, cfg):
    from src.logic.mathematical_contract import extensive_form_inputs, prepare_model_data

    solver = reference_solver_config()
    context = prepare_effective_native(data, cfg, solver)
    native, native_cfg = extensive_form_inputs(data, cfg)
    native = prepare_model_data(native, native_cfg)
    model = S1ISymbolicModel()
    built = populate_native_model(GP, GRB, model, native, native_cfg, solver,
                                  effective_context=context)
    return model, built, context, native, native_cfg


def plan(baseline, cfg, monkeypatch, *, K=1, waste_shipping=False, use_candidate=False):
    from src.logic import optimization_gurobipy_stochastic as core

    data = prepare_case(baseline, cfg, K=K)
    model, built, context, native, nc = construct(data, cfg)
    w = "N" if use_candidate else "W"
    if use_candidate:
        built.open_candidate["N"].set_value(1)
    for s in native.scenarios:
        for t in native.periods:
            total = 0
            for p in native.products:
                amount = native.supply_s[s, "O", p, t]
                built.flow_od[s, "O", w, p, t].set_value(amount)
                built.flow_dc[s, w, "C", p, t].set_value(amount)
                total += amount
            r = native.reception_capacity[w] * 30
            h = native.shipping_capacity[w] * 30
            built.emergency_reception_capacity[s, w, t].set_value(max(0, total - r))
            built.emergency_shipping_capacity[s, w, t].set_value(
                max(0, total - h) + float(waste_shipping))
    monkeypatch.setattr(core, "_value", lambda v: float(pyo.value(v)))
    monkeypatch.setattr(core, "_expression_value", lambda v: float(pyo.value(v)))
    objective = float(pyo.value(model.symbolic.objective.expr))
    args = {name: getattr(built, name) for name in (
        "flow_od", "flow_dc", "flow_oc", "flow_dd", "inventory", "unmet_demand",
        "emergency_static_capacity", "emergency_reception_capacity", "emergency_shipping_capacity",
        "open_candidate", "candidate_capacity", "expand_warehouse", "expand_capacity",
        "bulkify_warehouse", "bulk_capacity", "investment_costs", "expected_costs",
        "scenario_costs",
    )}
    result = _extract_stochastic_result(
        data=native, model_config=nc, solver_config=reference_solver_config(),
        model=SimpleNamespace(ObjVal=objective, ObjBound=0), GRB=GRB,
        status="time_limit", runtime_seconds=0,
        metadata={"objective_bound": 0, "gurobi_status_code": 9,
                  "gurobi_status_name": "TIME_LIMIT"}, **args,
    )
    if cfg.mode == "det":
        project_deterministic_result(result)
    return data, context, result


@pytest.mark.parametrize("mode", ["det", "sto"])
@pytest.mark.parametrize("K", range(1, 7))
def test_versioned_derivative_preserves_original_and_scales_once(mode, K):
    base, cfg = fixture(mode)
    before = copy.deepcopy(base)
    data = prepare_case(base, cfg, K=K)
    assert base == before
    assert identity(base, cfg) == before.metadata["effective_baseline"]["input_sha256"]
    assert data.max_candidate_capacity["N"] == K * base.max_candidate_capacity["N"]
    assert data.max_expand_capacity["W"] == K * base.max_expand_capacity["W"]
    assert data.candidate_capacity_cost == base.candidate_capacity_cost
    assert data.static_capacity == base.static_capacity
    assert data.max_bulk_capacity == base.max_bulk_capacity
    assert verify_case(data, cfg)["reference_candidate_tonnes"]["N"] == 50
    assert data.metadata[KEY]["input_sha256"] != identity(data, cfg)
    with pytest.raises(ValueError, match="immutable"):
        prepare_case(data, cfg)


@pytest.mark.parametrize("mode", ["det", "sto"])
def test_shipping_cost_shared_products_units_and_cumulative_bounds(mode):
    base, cfg = fixture(mode)
    data = prepare_case(base, cfg, K=2, profile="P8")
    model, built, ctx, native, _nc = construct(data, cfg)
    count = len(native.scenarios) * len(native.warehouses) * len(native.periods)
    assert len(built.emergency_shipping_capacity) == count
    assert len([n for n in model.constraints if n.startswith("s1i_candidate_")]) == (
        len(native.scenarios) * len(native.periods) * 3)
    assert len(ctx.rows) == len(native.scenarios) * len(native.products) * 2
    costs, _ = coefficients(model.symbolic.objective.expr)
    for s in native.scenarios:
        for t in native.periods:
            key = (s, "N", t)
            assert costs["emergency_shipping_capacity", key] == 45000 * native.scenario_prob[s]
            assert built.emergency_shipping_capacity[key].ub == ctx.s1i["availability_tonnes"][s][t]
            row = model.constraints[f"shipping_capacity[{s},N,{t}]"]
            terms, _ = coefficients(row.body)
            assert terms["emergency_shipping_capacity", key] == -1
            assert sum(1 for family, _index in terms if family == "flow_dc") == 4
            assert sum(1 for family, _index in terms if family == "flow_dd") == 2
    s = native.scenarios[0]
    assert ctx.s1i["availability_tonnes"][s]["t2"] > sum(
        native.supply_s[s, o, p, "t2"] for o in native.origins for p in native.products)


@pytest.mark.parametrize("mode", ["det", "sto"])
def test_candidate_link_reference_remains_fixed_across_K(mode):
    base, cfg = fixture(mode)
    signatures = []
    for k in (1, 2, 6):
        model, _built, _ctx, _native, _nc = construct(prepare_case(base, cfg, K=k), cfg)
        signatures.append({n: coefficients(row.body) for n, row in model.constraints.items()
                           if n.startswith("s1i_candidate_")})
    assert signatures[0] == signatures[1] == signatures[2]


@pytest.mark.parametrize("mode", ["det", "sto"])
@pytest.mark.parametrize("small_handling", [False, True])
def test_hand_assigned_dense_vectors_independent_costs_and_physical_units(
    mode, small_handling, monkeypatch,
):
    base, cfg = fixture(mode, small_handling=small_handling)
    data, ctx, result = plan(base, cfg, monkeypatch)
    finish_effective_result(ctx, result)
    report = result.metadata["effective_validation"]
    assert report["status"] == "accepted", report["failure_samples"]
    assert report["s1i_zero_penalties"]["satisfactory"] is (not small_handling)
    assert report["cost_reconstruction_sparse_rounding_budgets"]["emergency_shipping"] == 0
    assert "expected_emergency_capacity" not in result.metrics["objective_values"]
    assert "total_emergency_capacity" not in result.metrics
    econ = result.metrics["objective_values"]["economic_cost"]
    assert result.objective_value == pytest.approx(econ + sum(
        result.cost_breakdown[k] for k in (
            "unmet_demand", "emergency_static", "emergency_reception", "emergency_shipping")))
    assert dense_vector_coverage(data, cfg, result)["status"] == "accepted"


@pytest.mark.parametrize("mode", ["det", "sto"])
def test_open_candidate_without_static_capacity_cannot_operate(mode, monkeypatch):
    base, cfg = fixture(mode)
    _data, ctx, result = plan(base, cfg, monkeypatch, use_candidate=True)
    finish_effective_result(ctx, result)
    report = result.metadata["effective_validation"]
    assert report["status"] == "rejected"
    assert report["families"]["physical_static_basis"]["failed"] > 0
    assert report["families"]["s1i_candidate_link"]["failed"] > 0


@pytest.mark.parametrize("defect", ["missing", "duplicate", "wrong_case", "wrong_source"])
def test_incomplete_or_relabelled_returns_fail(defect, monkeypatch):
    base, cfg = fixture()
    _data, ctx, result = plan(base, cfg, monkeypatch)
    if defect == "missing":
        result.emergency_capacity.pop()
    elif defect == "duplicate":
        result.emergency_capacity.append(dict(result.emergency_capacity[-1]))
    else:
        key = "mvp3_s1i_input_sha256" if defect == "wrong_case" else "mvp3_s1i_source_sha256"
        result.metadata[key] = "0" * 64
    finish_effective_result(ctx, result)
    assert result.metadata["effective_validation"]["status"] == "rejected"


@pytest.mark.parametrize("change", [
    lambda d, c: d.candidate_capacity_cost.update(N=40000),
    lambda d, c: d.static_capacity.update(W=0),
    lambda d, c: d.emergency_reception_capacity_penalty.update(N=0),
    lambda d, c: d.max_bulk_capacity.update(N=1),
    lambda d, c: setattr(c, "candidate_shipping_daily_factor", 0.3),
])
def test_unproved_data_are_rejected_before_native_import(change):
    base, cfg = fixture(change=change)
    with pytest.raises(ValueError, match="S1-I"):
        prepare_case(base, cfg)


@pytest.mark.parametrize("defect", [
    "shipping_rate", "availability", "remove_outer", "remove_marker", "remove_both",
])
def test_extension_integrity_cannot_be_silently_downgraded(defect):
    base, cfg = fixture()
    data = prepare_case(base, cfg)
    if defect == "shipping_rate":
        data.metadata[KEY]["shipping_penalty_BRL_t"] = 0
    elif defect == "availability":
        data.metadata[KEY]["availability_tonnes"]["deterministic"]["t2"] = 0
    elif defect == "remove_outer":
        del data.metadata[KEY]
    elif defect == "remove_marker":
        del data.metadata["effective_baseline"][KEY]
    else:
        del data.metadata[KEY]
        del data.metadata["effective_baseline"][KEY]
    with pytest.raises(ValueError, match="S1-I"):
        prepare_effective_native(data, cfg, reference_solver_config())
    with pytest.raises(RuntimeError, match="withheld"):
        require_execution_withheld(data)


def test_no_legacy_bundle_or_pyomo_fallback(tmp_path):
    from src.logic.optimization_pyomo import build_model

    base, cfg = fixture()
    data = prepare_case(base, cfg)
    with pytest.raises(ValueError, match="historical"):
        write_bundle(tmp_path / "bad", {(215, "det"): (data, cfg)}, {})
    assert not (tmp_path / "bad").exists()
    with pytest.raises(ValueError, match="native-only"):
        build_model(data, cfg)


@pytest.mark.parametrize("sign", [1, -1])
def test_fixed_tolerances_and_aggregate_residual_cannot_be_cancelled(monkeypatch, sign):
    base, cfg = fixture()
    data, ctx, result = plan(base, cfg, monkeypatch)
    with pytest.raises(ValueError, match="frozen independent tolerances"):
        validate_solution(data, cfg, result, absolute_tolerance=1)
    # Each 0.75*tau row passes a local zero test; their sum is deliberately not zero.
    for row in result.emergency_capacity:
        if row["warehouse"] == "W" and row["capacity_type"] == "shipping":
            row["value"] = sign * 0.75 * ZERO_TOLERANCE
    amount = sign * 45000 * 1.5 * ZERO_TOLERANCE
    result.cost_breakdown["emergency_shipping"] += amount
    result.objective_value += amount
    finish_effective_result(ctx, result)
    report = result.metadata["effective_validation"]
    assert report["status"] == "accepted"
    assert not report["s1i_zero_penalties"]["satisfactory"]


def test_K_ledger_stops_each_mode_without_forcing_common_reference(monkeypatch):
    state = initial_state()
    for mode, stop in (("det", 2), ("sto", 3)):
        base, cfg = fixture(mode)
        for k in range(1, stop + 1):
            assert next_K(state, mode) == k
            data, _ctx, result = plan(base, cfg, monkeypatch, K=k, waste_shipping=k < stop)
            state = record_result(state, data, cfg, result)
        assert next_K(state, mode) is None
        assert state["modes"][mode]["K_ref"] == stop
        with pytest.raises(ValueError, match="next active"):
            record_result(state, data, cfg, result)
    assert state["modes"]["det"]["K_ref"] != state["modes"]["sto"]["K_ref"]
    assert not state["execution_authorized"]


def test_K_ledger_exhaustion_and_baseline_continuity(monkeypatch):
    base, cfg = fixture()
    state = initial_state()
    for k in range(1, 7):
        data, _ctx, result = plan(base, cfg, monkeypatch, K=k, waste_shipping=True)
        state = record_result(state, data, cfg, result)
    assert next_K(state, "det") is None
    assert state["modes"]["det"]["status"] == "exhausted"
    assert len(state["modes"]["det"]["receipts"]) == 6
    assert next_K(state, "sto") == 1
    state = initial_state()
    data, _ctx, result = plan(base, cfg, monkeypatch, waste_shipping=True)
    state = record_result(state, data, cfg, result)
    other, cfg = fixture(small_handling=True)
    changed, _ctx, result = plan(other, cfg, monkeypatch, K=2)
    with pytest.raises(ValueError, match="baseline changed"):
        record_result(state, changed, cfg, result)


def test_no_incumbent_keeps_nulls_and_does_not_select_K():
    base, cfg = fixture()
    data = prepare_case(base, cfg)
    extension = data.metadata[KEY]
    result = OptimizationResult(status="time_limit", metadata={
        "mvp3_s1i_input_sha256": extension["input_sha256"],
        "mvp3_s1i_source_sha256": extension["source_sha256"],
    })
    state = record_result(initial_state(), data, cfg, result)
    assert next_K(state, "det") == 2
    assert state["modes"]["det"]["K_ref"] is None
    assert asdict(result)["objective_value"] is None and result.mip_gap is None
    assert result.flows == []
