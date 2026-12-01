"""Mocked pre-import admission refusal, never a model or optimizer invocation."""

import pytest

from src.logic import optimization, optimization_gurobipy, optimization_gurobipy_stochastic
from src.logic.mvp3_s1i import prepare_case
from src.logic.native_effective import reference_solver_config
from tests.test_mvp3_s1i import fixture


@pytest.mark.parametrize("mode", ["det", "sto"])
@pytest.mark.parametrize("entry", ["facade", "native", "extensive"])
def test_new_variant_refuses_before_license_import_allocation_and_optimizer(
    mode, entry, monkeypatch,
):
    def forbidden(*args, **kwargs):
        pytest.fail("License/import/model/optimizer seam must not be reached.")

    base, cfg = fixture(mode)
    data = prepare_case(base, cfg)
    monkeypatch.setattr(optimization, "configure_gurobi_wls_license", forbidden)
    monkeypatch.setattr(optimization_gurobipy, "_import_gurobi", forbidden)
    for name in ("_import_gurobi", "create_native_model", "_optimize_scalar"):
        monkeypatch.setattr(optimization_gurobipy_stochastic, name, forbidden)
    call = {
        "facade": optimization.solve_model,
        "native": optimization_gurobipy.solve_model_gurobipy,
        "extensive": optimization_gurobipy_stochastic.solve_stochastic_model_gurobipy,
    }[entry]
    solver = reference_solver_config()
    if entry == "facade":
        with pytest.raises(RuntimeError, match="S1-I native execution is withheld"):
            call(data, cfg, solver)
    else:
        # Explicit native scientific entry is now enabled only for the reference
        # profile. A changed budget must still fail before license/engine seams.
        solver.time_limit = 60
        with pytest.raises(ValueError, match="approved Rev4"):
            call(data, cfg, solver)
