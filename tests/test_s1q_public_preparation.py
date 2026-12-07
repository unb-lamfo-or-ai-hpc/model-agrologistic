"""Prospective S1-Q analytical targets and symbolic rows, without native solves."""

import pyomo.environ as pyo
import pytest

from scripts.s1q_public_controls import (
    EXPECTED_OBJECTIVES,
    GUARD_CONTROLS,
    NATIVE_CONTROLS,
    catalog,
    guarded_witness,
    witness,
)
from src.logic.native_effective import (
    finish_effective_result,
    prepare_effective_native,
    reference_solver_config,
)
from tests.test_mvp3_s1i import construct


@pytest.mark.parametrize("mode", ["det", "sto"])
@pytest.mark.parametrize("name", NATIVE_CONTROLS)
def test_literal_public_target_satisfies_native_symbolic_rows_and_independent_validator(mode, name):
    data, cfg, result = witness(name, mode)
    model, built, ctx, _native, _nc = construct(data, cfg)

    def scenario(row):
        return row["scenario"] if mode == "sto" else "deterministic"

    for row in result.flows:
        s, p, t, value = scenario(row), row["product"], row["period"], row["value"]
        if row["route_type"] == "OD":
            built.flow_od[s, row["origin"], row["warehouse"], p, t].set_value(value)
        else:
            built.flow_dc[s, row["warehouse"], row["customer"], p, t].set_value(value)
    for row in result.inventories:
        built.inventory[scenario(row), row["warehouse"], row["product"], row["period"]].set_value(
            row["value"])
    for row in result.emergency_capacity:
        family = getattr(built, "emergency_" + row["capacity_type"] + "_capacity")
        family[scenario(row), row["warehouse"], row["period"]].set_value(row["value"])
    for row in result.warehouse_decisions:
        if row["warehouse"] in data.candidate_warehouses:
            built.open_candidate[row["warehouse"]].set_value(row["open"])
            built.candidate_capacity[row["warehouse"]].set_value(row["candidate_capacity"])
    target = float(EXPECTED_OBJECTIVES[name])
    assert result.objective_value == pytest.approx(target, rel=1e-10, abs=1e-6)
    assert pyo.value(model.symbolic.objective.expr) == pytest.approx(target, rel=1e-10, abs=1e-6)
    for row in model.constraints.values():
        body = pyo.value(row.body)
        assert row.lower is None or body >= pyo.value(row.lower) - 1e-6
        assert row.upper is None or body <= pyo.value(row.upper) + 1e-6
    assert len(list(model.symbolic.component_data_objects(pyo.Var))) <= 256
    assert len(model.constraints) <= 512
    assert len(model.indicators) <= 64
    finish_effective_result(ctx, result)
    report = result.metadata["effective_validation"]
    assert report["status"] == "accepted", report.get("failure_samples")
    assert report["s1i_zero_penalties"]["satisfactory"] is (
        name in {"zero_reference", "candidate_K2"})
    assert result.metadata["evidence_kind"] == "manually_assigned_witness_no_optimizer"
    assert result.mip_gap is None


@pytest.mark.parametrize("mode", ["det", "sto"])
@pytest.mark.parametrize("name", GUARD_CONTROLS)
def test_public_faults_are_validator_controls_not_native_infeasibility_claims(mode, name):
    data, cfg, result = guarded_witness(name, mode)
    if name == "changed_shipping_penalty":
        with pytest.raises(ValueError, match="S1-I"):
            prepare_effective_native(data, cfg, reference_solver_config())
        return
    ctx = prepare_effective_native(data, cfg, reference_solver_config())
    finish_effective_result(ctx, result)
    report = result.metadata["effective_validation"]
    if name.endswith("residue_sum"):
        assert report["status"] == "accepted", report.get("failure_samples")
        assert not report["s1i_zero_penalties"]["satisfactory"]
    else:
        assert report["status"] == "rejected"
    assert "gurobi_status_code" not in result.metadata


def test_catalog_keeps_native_observations_null_and_has_no_private_controls():
    rows = catalog()
    assert len(rows) == len({r["id"] for r in rows}) == 32
    assert sum(r["kind"] == "prospective_native_positive" for r in rows) == 16
    assert sum(r["kind"] == "non_native_guard" for r in rows) == 16
    assert all(r["observed_native_status"] is None for r in rows)
    assert all("h215" not in r["id"] for r in rows)
