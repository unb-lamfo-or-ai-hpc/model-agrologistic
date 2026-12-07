"""Policy entry checks without importing a native engine or executing a model."""
import argparse
import builtins
import json
import os
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

from scripts import run_mvp3_policy_case as runner
from src.logic.mvp3_s1i import _seal_state

ROOT = Path(__file__).resolve().parents[1]
REVIEWS = {
    "det": "mvp3_det_k4_v2_2305484_review_20261201.json",
    "sto": "mvp3_sto_k4_mem384_2307824_review_20261202.json",
}


@pytest.fixture(autouse=True)
def reject_native_imports(monkeypatch):
    """Check this test's behavior even if another suite already loaded Gurobi."""
    original = builtins.__import__

    def guarded(name, *args, **kwargs):
        if name.split(".")[0] in {"gurobipy", "highspy", "pyscipopt"}:
            raise AssertionError("Policy test attempted a native solver import.")
        return original(name, *args, **kwargs)

    monkeypatch.setattr(builtins, "__import__", guarded)


@pytest.fixture(autouse=True)
def frozen_policy_campaign_source(monkeypatch):
    """Replay the historical package identity alongside newer source files."""
    from src.logic import parametric_scenarios

    monkeypatch.setattr(parametric_scenarios, "source_identity", lambda: runner.SOURCE)


def test_new_source_is_rejected_for_frozen_policy_package(tmp_path, monkeypatch):
    from src.logic import parametric_scenarios

    monkeypatch.setattr(parametric_scenarios, "source_identity", lambda: "0" * 64)
    with pytest.raises(ValueError, match="Use the preserved v2 scientific source"):
        runner.check(args_for(tmp_path))


def args_for(tmp_path, mode="det", profile="P3"):
    report = json.loads((ROOT / "docs/evidence" / REVIEWS[mode]).read_bytes())
    ref = tmp_path / ("reference-" + mode)
    ref.mkdir()
    for name, value in (("summary", report["summary"]), ("ledger", report["original_ledger"]),
                        ("request", report["request"])):
        runner.write(ref / (name + ".json"), value)
    license_file = tmp_path / "synthetic.lic"
    license_file.write_text("SYNTHETIC_TEST_ONLY")
    return argparse.Namespace(stage=ROOT, reference=ref, mode=mode, profile=profile,
                              output=tmp_path / "new-policy", license_file=license_file,
                              ack=runner.ACK)


@pytest.mark.parametrize("mode", ["det", "sto"])
@pytest.mark.parametrize("profile,alpha", [("P3", .6), ("P4", .5)])
def test_reviewed_reference_profile_and_source_without_native(tmp_path, mode, profile, alpha):
    result = runner.check(args_for(tmp_path, mode, profile))
    assert result["K"] == 4 and result["alpha"] == alpha and result["beta"] is None
    assert result["reference_ledger_sha256"] == runner.REFERENCE_LEDGER[mode]
    assert not result["optimizer_called"]


def test_preflight_with_preexisting_native_module_still_blocks_new_imports(tmp_path, monkeypatch):
    monkeypatch.setitem(sys.modules, "gurobipy", SimpleNamespace())
    assert not runner.check(args_for(tmp_path))["optimizer_called"]
    with pytest.raises(AssertionError, match="native solver import"):
        __import__("gurobipy")


@pytest.mark.parametrize("change", ["unsatisfied", "other_mode", "resealed_different_ledger", "P0"])
def test_reference_and_consumed_baseline_rejections(tmp_path, change):
    args = args_for(tmp_path)
    summary_path = args.reference / "summary.json"
    if change == "unsatisfied":
        summary = runner.read(summary_path)
        summary["satisfactory"] = False
        summary_path.write_text(json.dumps(summary))
    elif change == "other_mode":
        args.mode = "sto"
    elif change == "resealed_different_ledger":
        path = args.reference / "ledger.json"
        ledger = runner.read(path)
        ledger["modes"]["sto"]["baseline_input_sha256"] = "changed"
        path.write_text(json.dumps(_seal_state(ledger)))
    else:
        args.profile = "P0"
    with pytest.raises(ValueError):
        runner.check(args)


def test_manual_child_only_license_and_originals_preserved(tmp_path, monkeypatch):
    args = args_for(tmp_path, "sto", "P4")
    args.stage = tmp_path / "separate-source-stage"
    source_check = runner.stage_imports
    monkeypatch.setattr(runner, "stage_imports", lambda _: source_check(ROOT))
    originals = {p: p.read_bytes() for p in args.reference.iterdir()}
    monkeypatch.setattr(runner, "require_compute", lambda: None)
    parent_license = os.environ.get("GRB_LICENSE_FILE")
    calls = []

    def child(argv, **kwargs):
        calls.append(argv)
        request = runner.read(args.output / "request.json")
        assert (request["mode"], request["profile"], request["K"]) == ("sto", "P4", 4)
        assert kwargs["env"]["GRB_LICENSE_FILE"] == str(args.license_file.resolve())
        assert kwargs["timeout"] == 43140
        runner.write(args.output / "summary.json", {"status": "time_limit", "objective": None})
        return SimpleNamespace(returncode=0)

    monkeypatch.setattr(runner.subprocess, "run", child)
    assert runner.run(args) == 0
    assert len(calls) == 1 and "_solve" in calls[0]
    assert os.environ.get("GRB_LICENSE_FILE") == parent_license
    with pytest.raises(FileExistsError):
        runner.run(args)
    assert len(calls) == 1
    assert {p: p.read_bytes() for p in args.reference.iterdir()} == originals


def test_actual_worker_failure_has_no_automatic_retry(tmp_path, monkeypatch):
    args = args_for(tmp_path)
    args.stage = tmp_path / "separate-source-stage"
    source_check = runner.stage_imports
    monkeypatch.setattr(runner, "stage_imports", lambda _: source_check(ROOT))
    monkeypatch.setattr(runner, "require_compute", lambda: None)
    calls = []

    def child(*argv, **kwargs):
        calls.append(argv)
        runner.write(args.output / "worker-failure.json",
                     {"error_class": "GurobiError", "native_error_code": 10009})
        return SimpleNamespace(returncode=1)

    monkeypatch.setattr(runner.subprocess, "run", child)
    assert runner.run(args) == 1
    assert len(calls) == 1
    failure = runner.read(args.output / "terminal.json")["worker_failure"]
    assert failure["native_error_code"] == 10009


def test_login_execution_refused_without_native(monkeypatch):
    monkeypatch.delenv("SLURM_STEP_ID", raising=False)
    with pytest.raises(ValueError, match="compute step"):
        runner.require_compute()
