"""Exercise the complete 32-control worker protocol with analytical doubles only."""

from types import SimpleNamespace

import pytest

from scripts import qualify_s1q_native as runner
from scripts.s1q_public_controls import catalog, witness
from src.logic import optimization_gurobipy as facade
from src.logic.s1q_public_admission import require_active


def test_worker_visits_exactly_16_native_seams_and_16_validator_guards(tmp_path, monkeypatch):
    calls = []

    class PublicEnvironment:
        def __init__(self, *, empty):
            assert empty is True

        def __enter__(self):
            calls.append("environment_enter")
            return self

        def setParam(self, name, value):
            assert (name, value) == ("OutputFlag", 0)

        def start(self):
            calls.append("environment_start")

        def __exit__(self, *args):
            calls.append("environment_dispose")

    fake_gp = SimpleNamespace(Env=PublicEnvironment,
                              gurobi=SimpleNamespace(version=lambda: (14, 0, 0)))
    monkeypatch.setattr(runner, "import_native_api", lambda: fake_gp)
    monkeypatch.setattr(runner, "engine_fingerprint", lambda: {"PUBLIC_MOCK_ENGINE": "test_only"})
    plan = {"controls": catalog()}
    monkeypatch.setattr(runner, "verify_plan", lambda *_: (tmp_path, plan))

    def mock_solve(data, cfg, solver, *, native_environment, native_phase_hook):
        control_id = require_active(data, cfg, solver)
        assert isinstance(native_environment, PublicEnvironment)
        calls.append(control_id)
        model = SimpleNamespace(NumVars=128, NumConstrs=256, NumGenConstrs=8,
                                update=lambda: None)
        for phase in ("native_ready", "optimization", "export_validation"):
            native_phase_hook(phase, model, None)
        name = control_id.split("-", 2)[2]
        _, _, result = witness(name, cfg.mode)
        result.status = "optimal"
        result.metadata.update(
            gurobi_status_code=2,
            native_model_lifecycle=[{"status": "disposed"}],
            effective_native_parameters={
                "gurobi_version": [14, 0, 0],
                "configured": {"Method": -1, "Threads": 0, "TimeLimit": 60},
                "full_public_default_audit": {
                    "checked": 181, "nondefaults": ["OutputFlag", "TimeLimit"]}})
        return result

    monkeypatch.setattr(facade, "solve_model_gurobipy", mock_solve)
    state = {"plan_sha256": runner.sha(runner.encoded(plan)), "phase": "test", "receipts": 0}
    runner.run_worker(tmp_path, plan, state)
    report = runner.read(tmp_path / "worker-result.json")
    assert len(report["records"]) == 32
    assert sum(c.startswith("s1q-") for c in calls) == 16
    assert len(set(c for c in calls if c.startswith("s1q-"))) == 16
    assert calls[0:2] == ["environment_enter", "environment_start"]
    assert calls[-1] == "environment_dispose"
    assert report["owned_environment_disposed"] is True
    assert report["production_or_license_capacity_qualified"] is False
    # The complete worker -> JSON -> collector boundary is essential: guard
    # diagnostics contain tuples in memory and lists after serialization.
    runner.verify_report(tmp_path, plan)
    target = "s1q-det-closed_candidate"
    receipt_path = tmp_path / (target + ".json")
    receipt = runner.read(receipt_path)
    assert receipt["validation"]["status"] == "rejected"
    receipt["validation"]["status"] = "accepted"
    receipt_path.write_bytes(runner.encoded(receipt))
    for row in report["records"]:
        if row["id"] == target:
            row["sha256"] = runner.sha(receipt_path.read_bytes())
    (tmp_path / "worker-result.json").write_bytes(runner.encoded(report))
    with pytest.raises(ValueError, match="Independent collected"):
        runner.verify_report(tmp_path, plan)
