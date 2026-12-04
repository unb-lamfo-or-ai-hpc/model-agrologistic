"""Scientific stopping/admission and beta accounting; no native engine or solver."""

import argparse
import builtins
import json
import os
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

from scripts import run_mvp3_beta_frontier as runner

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(autouse=True)
def forbid_native_imports(monkeypatch):
    """Observe this test's imports without assuming an empty global module cache."""
    original = builtins.__import__
    attempts = []

    def guarded(name, *args, **kwargs):
        if name == "gurobipy" or name.startswith("gurobipy."):
            attempts.append(name)
            raise AssertionError("No native import is allowed in beta preparation tests")
        return original(name, *args, **kwargs)

    monkeypatch.setattr(builtins, "__import__", guarded)
    yield
    assert not attempts


def previous(profile="P1", K=1, decision="target_met", beta95=False):
    return {
        "profile": profile,
        "K": K,
        "decision": decision,
        "beta_095_met": beta95,
        "proven_lower_K_infeasible": list(range(1, K)),
    }


def test_start_two_modes_at_beta90_K1_only():
    assert runner.admit(1, "P1", None) == []
    for K, profile in [(2, "P1"), (1, "P2"), (3, "P1"), (1, "P3")]:
        with pytest.raises(ValueError):
            runner.admit(K, profile, None)


@pytest.mark.parametrize("profile", ["P1", "P2"])
def test_authorized_initial_four_are_independent_K1_only(profile):
    assert runner.admit(1, profile, None, initial_four=True) == []
    with pytest.raises(ValueError, match="K1 only"):
        runner.admit(2, profile, None, initial_four=True)
    with pytest.raises(ValueError, match="K1 only"):
        runner.admit(1, profile, previous(), initial_four=True)


def test_stop_at_first_valid_target_and_reuse_beta95():
    with pytest.raises(ValueError, match="met"):
        runner.admit(2, "P1", previous())
    assert runner.admit(1, "P2", previous()) == []
    with pytest.raises(ValueError, match="already witnessed"):
        runner.admit(1, "P2", previous(beta95=True))


def test_advance_requires_same_target_native_infeasibility():
    assert runner.admit(2, "P1", previous(decision="native_infeasible")) == [1]
    assert runner.admit(2, "P2", previous("P2", decision="native_infeasible")) == [1]
    with pytest.raises(ValueError, match="same beta"):
        runner.admit(2, "P2", previous(decision="native_infeasible"))
    with pytest.raises(ValueError):
        runner.admit(3, "P1", previous(K=2, decision="native_infeasible"))


def test_beta95_at_first_beta90_K_inherits_excluded_lower_K():
    assert runner.admit(2, "P2", previous(K=2)) == [1]
    bad = previous(K=2)
    bad["proven_lower_K_infeasible"] = []
    with pytest.raises(ValueError, match="Incomplete"):
        runner.admit(2, "P2", bad)


def test_censoring_and_invalid_vectors_do_not_advance():
    with pytest.raises(ValueError, match="Unresolved"):
        runner.admit(2, "P1", previous(decision="hold_unresolved"))
    for status, code in [("time_limit", 9), ("unknown", 4), ("error", None)]:
        r = SimpleNamespace(
            status=status,
            has_solution=False,
            metadata={
                "gurobi_status_code": code,
                "effective_validation": {"status": "no_usable_incumbent"},
            },
        )
        assert runner.classify(r, [], "P1") == "hold_unresolved"
    r.status = "infeasible"
    r.metadata["gurobi_status_code"] = 3
    assert runner.classify(r, [], "P1") == "native_infeasible"


@pytest.mark.parametrize("mode", ["det", "sto"])
def test_product_scenario_floor_cannot_be_replaced_by_aggregate(mode):
    scenarios = ["low", "high"] if mode == "sto" else []
    cfg = SimpleNamespace(mode=mode)
    data = SimpleNamespace(
        products=["A", "B"], scenarios=scenarios, domestic_customers=["C"], periods=["T"]
    )
    data.demand_dom = {("C", "A", "T"): 100.0, ("C", "B", "T"): 900.0}
    data.demand_dom_s = {
        (s, c, p, t): v for s in scenarios for (c, p, t), v in data.demand_dom.items()
    }
    unmet = []
    for s in scenarios if mode == "sto" else [None]:
        for p, value in [("A", 20.0), ("B", 0.0)]:
            row = {"customer": "C", "product": p, "period": "T", "value": value}
            if s is not None:
                row["scenario"] = s
            unmet.append(row)
    rows = runner.beta_rows(data, cfg, SimpleNamespace(unmet_demand=unmet))
    assert len(rows) == (4 if mode == "sto" else 2)
    assert all(not r["beta_090_met"] for r in rows if r["product"] == "A")
    assert all(r["beta_095_met"] for r in rows if r["product"] == "B")
    # Aggregate service is 98%; product A still fails the 90% floor.


def test_valid_time_limited_incumbent_can_stop_service_search():
    r = SimpleNamespace(
        status="time_limit",
        has_solution=True,
        metadata={
            "gurobi_status_code": 9,
            "effective_validation": {
                "status": "accepted",
                "effective_policy_validation": {
                    "status": "accepted",
                    "rows": [{"control": "beta", "fraction": 0.9, "status": "accepted"}],
                },
            },
        },
    )
    assert runner.classify(r, [{"beta_090_met": True}], "P1") == "target_met"
    r.metadata["effective_validation"]["status"] = "rejected"
    assert runner.classify(r, [{"beta_090_met": True}], "P1") == "hold_unresolved"


def args_for(tmp_path, mode="det"):
    name = (
        "mvp3_det_k4_v2_2305484_review_20261201.json"
        if mode == "det"
        else "mvp3_sto_k4_mem384_2307824_review_20261202.json"
    )
    r = json.loads((ROOT / "docs/evidence" / name).read_bytes())
    ref = tmp_path / "original-reference"
    ref.mkdir()
    for key, obj in [
        ("request", r["request"]),
        ("summary", r["summary"]),
        ("ledger", r["original_ledger"]),
    ]:
        runner.base.write(ref / (key + ".json"), obj)
    license_file = tmp_path / "fixture.lic"
    license_file.write_text("SYNTHETIC_TEST_ONLY")
    return argparse.Namespace(
        stage=ROOT,
        reference=ref,
        mode=mode,
        K=1,
        profile="P1",
        previous=None,
        output=tmp_path / "new-beta-result",
        license_file=license_file,
        ack=runner.ACK,
    )


@pytest.mark.parametrize("mode", ["det", "sto"])
@pytest.mark.parametrize("profile", ["P1", "P2"])
def test_real_reference_check_K1_no_alpha_or_native(tmp_path, mode, profile):
    args = args_for(tmp_path, mode)
    args.profile = profile
    args.initial_four = True
    result = runner.check(args)
    assert (result["K"], result["beta"], result["alpha"]) == (1, runner.BETAS[profile], None)
    assert result["mode"] == mode and not result["optimizer_called"]
    assert result["reference_ledger_sha256"] == runner.base.REFERENCE_LEDGER[mode]


def test_child_only_license_single_manual_start_and_original_preservation(tmp_path, monkeypatch):
    args = args_for(tmp_path, "sto")
    args.stage = tmp_path / "separate-source"
    source_check = runner.base.stage_imports
    monkeypatch.setattr(runner.base, "stage_imports", lambda _: source_check(ROOT))
    monkeypatch.setattr(runner.base, "require_compute", lambda: None)
    originals = {p: p.read_bytes() for p in args.reference.iterdir()}
    parent_license = os.environ.get("GRB_LICENSE_FILE")
    calls = []

    def child(argv, **kwargs):
        calls.append(argv)
        request = runner.base.read(args.output / "request.json")
        assert (request["mode"], request["profile"], request["K"]) == ("sto", "P1", 1)
        assert request["alpha"] is None and request["beta"] == 0.9
        assert kwargs["env"]["GRB_LICENSE_FILE"] == str(args.license_file.resolve())
        assert kwargs["timeout"] == 43140
        runner.base.write(args.output / "summary.json", {"decision": "hold_unresolved"})
        return SimpleNamespace(returncode=0)

    monkeypatch.setattr(runner.subprocess, "run", child)
    assert runner.run(args) == 0
    with pytest.raises(FileExistsError):
        runner.run(args)
    assert len(calls) == 1
    assert os.environ.get("GRB_LICENSE_FILE") == parent_license
    assert {p: p.read_bytes() for p in args.reference.iterdir()} == originals


@pytest.mark.parametrize("mode", ["det", "sto"])
@pytest.mark.parametrize("profile", ["P1", "P2"])
def test_worker_derives_requested_K1_profile_instead_of_fixed_K4(
    tmp_path,
    mode,
    profile,
    monkeypatch,
):
    from src.logic import effective_baseline, mvp3_chronology, optimization_gurobipy
    from src.logic.optimization import OptimizationResult
    from tests.test_mvp3_s1i import fixture

    args = args_for(tmp_path, mode)
    args.profile = profile
    args.initial_four = True
    baseline, cfg = fixture(mode)
    checked = runner.check(args)
    args.output.mkdir()
    runner.base.write(
        args.output / "request.json",
        {**checked, "stage": str(ROOT), "reference": str(args.reference), "previous": None},
    )
    monkeypatch.setattr(runner.base, "require_compute", lambda: None)
    monkeypatch.setattr(effective_baseline, "load_bundle", lambda *_: (baseline, cfg))
    monkeypatch.setattr(
        mvp3_chronology,
        "chronological_baseline",
        lambda *_: (
            baseline,
            {"corrected_input_sha256": runner.base.BASELINE[mode], "sha256": "fixture"},
        ),
    )
    monkeypatch.setattr(mvp3_chronology, "require_calendar_order", lambda *_: None)
    calls = []

    def no_native(data, config, solver):
        calls.append(data)
        assert data.metadata["mvp3_s1i"]["K"] == 1
        assert data.metadata["mvp3_s1i"]["profile"] == profile
        spec = data.metadata["effective_baseline"]["specification"]
        assert spec["beta"] == runner.BETAS[profile] and spec["alpha"] is None
        assert data.max_candidate_capacity == baseline.max_candidate_capacity
        assert config == cfg and solver.time_limit == 28800 and solver.threads == 0
        n = len(data.products) * (len(data.scenarios) if mode == "sto" else 1)
        return OptimizationResult(
            status="time_limit",
            objective_value=0.0,
            model_mode=mode,
            metadata={
                "gurobi_status_code": 9,
                "objective_bound": 0.0,
                "effective_validation": {
                    "status": "accepted",
                    "effective_policy_validation": {
                        "status": "accepted",
                        "rows": [
                            {
                                "control": "beta",
                                "fraction": runner.BETAS[profile],
                                "status": "accepted",
                            }
                            for _ in range(n)
                        ],
                    },
                },
            },
        )

    monkeypatch.setattr(optimization_gurobipy, "solve_model_gurobipy", no_native)
    runner.solve(args.output)
    summary = runner.base.read(args.output / "summary.json")
    assert len(calls) == 1 and summary["decision"] == "target_met"
    assert summary["K"] == 1 and summary["minimum_K_proven_for_target"]
    assert summary["beta_095_met"] and not summary["original_ledger_modified"]


def test_no_solver_check_preserves_previously_loaded_native_module(tmp_path, monkeypatch):
    marker = SimpleNamespace(test_only=True)
    monkeypatch.setitem(sys.modules, "gurobipy", marker)
    args = args_for(tmp_path)
    args.initial_four = True
    assert runner.check(args)["optimizer_called"] is False
    assert sys.modules["gurobipy"] is marker
