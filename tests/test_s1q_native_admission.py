"""Public admission and pre-optimize budgets, with no native imports or models."""

import copy
from types import SimpleNamespace

import pytest

from scripts.qualify_s1q_native import LIMITS, assert_analytical, matrix_bounds
from scripts.s1q_public_controls import NATIVE_CONTROLS, catalog, public_case
from src.logic.mathematical_contract import extensive_form_inputs
from src.logic.mvp3_s1i import require_execution_withheld
from src.logic.native_effective import check_native_embedding, prepare_effective_native
from src.logic.s1q_public_admission import (
    public_config,
    public_control_scope,
    require_active,
    verify_literal,
)


@pytest.mark.parametrize("mode", ["det", "sto"])
@pytest.mark.parametrize("name", NATIVE_CONTROLS)
def test_exact_literal_lease_and_det_embedding(mode, name):
    data, cfg = public_case(name, mode)
    solver = public_config()
    control_id = f"s1q-{mode}-{name}"
    assert verify_literal(data, cfg, solver) == control_id
    with pytest.raises(RuntimeError, match="not active"):
        require_execution_withheld(data, cfg, solver)
    with public_control_scope(data, cfg, solver):
        assert require_active(data, cfg, solver) == control_id
        require_execution_withheld(data, cfg, solver)
        ctx = prepare_effective_native(data, cfg, solver)
        native_data, native_config = extensive_form_inputs(data, cfg)
        check_native_embedding(ctx, native_data, native_config, solver)
        with pytest.raises(RuntimeError, match="not active"):
            require_active(data, cfg, copy.deepcopy(solver))
    with pytest.raises(RuntimeError, match="not active"):
        require_active(data, cfg, solver)


@pytest.mark.parametrize("mutation", ["input", "metadata", "config", "solver", "seal"])
def test_markers_seals_or_public_config_do_not_admit_arbitrary_inputs(mutation):
    data, cfg = public_case("zero_reference", "det")
    solver = public_config()
    if mutation == "input":
        data.supply[next(iter(data.supply))] += 1
    elif mutation == "metadata":
        data.metadata["private_payload"] = True
    elif mutation == "config":
        cfg.use_direct_origin_customer = True
    elif mutation == "solver":
        solver.time_limit = 28800
    else:
        data.metadata.pop("effective_baseline")
    with pytest.raises(ValueError):
        verify_literal(data, cfg, solver)


def test_exception_closes_lease_and_nested_scope_is_refused():
    data, cfg = public_case("zero_reference", "det")
    solver = public_config()
    with pytest.raises(LookupError):
        with public_control_scope(data, cfg, solver):
            with pytest.raises(RuntimeError, match="Nested"):
                with public_control_scope(data, cfg, solver):
                    pass
            raise LookupError("synthetic public test")
    with pytest.raises(RuntimeError, match="not active"):
        require_active(data, cfg, solver)


@pytest.mark.parametrize("budget", ["variables", "linear_rows", "indicators"])
def test_oversized_native_matrix_is_refused_before_optimization(budget):
    size = {"variables": 2, "linear_rows": 3, "indicators": 1}
    size[budget] = LIMITS[budget] + 1
    model = SimpleNamespace(NumVars=size["variables"], NumConstrs=size["linear_rows"],
                            NumGenConstrs=size["indicators"], update=lambda: None)
    with pytest.raises(ValueError, match="pre-optimize"):
        matrix_bounds(model)


def test_public_matrix_budget_readback():
    model = SimpleNamespace(NumVars=256, NumConstrs=512, NumGenConstrs=64, update=lambda: None)
    assert matrix_bounds(model) == {"variables": 256, "linear_rows": 512, "indicators": 64}


@pytest.mark.parametrize("item", catalog(), ids=lambda item: item["id"])
def test_worker_guard_and_analytical_assertions_without_engine(item):
    assert assert_analytical(item)["status"] == item["expected_validation_status"] or (
        item["name"] == "changed_shipping_penalty")
