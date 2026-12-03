"""Scientific-entry/continuation tests with hand-assigned vectors and no solver."""
import argparse
import json
import os
from dataclasses import replace
from types import SimpleNamespace

import pytest

from scripts import run_mvp3_single_case as runner
from scripts.s1q_public_controls import witness
from src.logic.mvp3_s1i import initial_state, record_result, require_execution_withheld
from src.logic.native_effective import (
    finish_effective_result,
    reference_solver_config,
)
from tests.test_mvp3_s1i import fixture, plan


@pytest.mark.parametrize("mode", ["det", "sto"])
def test_scientific_reference_admitted_without_importing_engine(mode):
    data, cfg, _ = witness("zero_reference", mode)
    require_execution_withheld(data, cfg, reference_solver_config())
    with pytest.raises(RuntimeError):
        require_execution_withheld(data)
    for solver in (replace(reference_solver_config(), threads=4),
                   replace(reference_solver_config(), time_limit=60),
                   replace(reference_solver_config(), seed=42)):
        with pytest.raises(ValueError):
            require_execution_withheld(data, cfg, solver)


@pytest.mark.parametrize("mode", ["det", "sto"])
@pytest.mark.parametrize("waste", [False, True])
def test_reuse_validation_preserves_stop_or_next_without_second_replay(mode, waste, monkeypatch):
    import src.logic.native_effective as native

    base, cfg = fixture(mode)
    data, context, result = plan(base, cfg, monkeypatch, waste_shipping=waste)
    finish_effective_result(context, result)
    monkeypatch.setattr(native, "finish_effective_result",
                        lambda *_: pytest.fail("duplicate validation"))
    state = record_result(initial_state(), data, cfg, result, revalidate=False)
    row = state["modes"][mode]
    assert row["next_K"] == (2 if waste else None)
    assert row["status"] == ("active" if waste else "satisfied")


def test_missing_validation_cannot_be_reused(monkeypatch):
    base, cfg = fixture()
    data, _, result = plan(base, cfg, monkeypatch)
    with pytest.raises(ValueError, match="validation"):
        record_result(initial_state(), data, cfg, result, revalidate=False)


def test_error_status_cannot_select_K_even_with_a_valid_zero_vector(monkeypatch):
    base, cfg = fixture()
    data, context, result = plan(base, cfg, monkeypatch)
    finish_effective_result(context, result)
    result.status = "error"
    state = record_result(initial_state(), data, cfg, result, revalidate=False)
    assert state["modes"]["det"]["status"] == "held"
    assert state["modes"]["det"]["K_ref"] is None


def test_k_jump_and_stopped_mode_refused(tmp_path, monkeypatch):
    with pytest.raises(ValueError, match="preceding"):
        runner.case_state({"mode": "det", "K": 3})
    base, cfg = fixture()
    data, _, result = plan(base, cfg, monkeypatch)
    state = record_result(initial_state(), data, cfg, result)
    path = tmp_path/"ledger.json"
    runner.write(path, state)
    with pytest.raises(ValueError, match="next active"):
        runner.case_state({"mode": "det", "K": 2, "previous_ledger": str(path)})


def test_one_child_child_only_license_and_existing_output_refusal(tmp_path, monkeypatch):
    bundle = tmp_path/"inputs"
    bundle.mkdir()
    (bundle/"manifest.json").write_text("{}")
    license_file = tmp_path/"fake.lic"
    license_file.write_text("SYNTHETIC_FIXTURE")
    output = tmp_path/"result"
    args = argparse.Namespace(bundle=bundle, license_file=license_file, output=output,
                              population=215, mode="det", K=1, previous_ledger=None, ack=runner.ACK)
    monkeypatch.setattr(runner, "require_compute", lambda: None)
    monkeypatch.setattr(os, "sched_getaffinity", lambda *_: {0}, raising=False)
    parent_license = os.environ.get("GRB_LICENSE_FILE")
    calls = []

    def child(argv, **kwargs):
        assert kwargs["env"]["GRB_LICENSE_FILE"] == str(license_file)
        assert kwargs["timeout"] == 43140
        calls.append(argv)
        runner.write(output/"summary.json", {"status": "time_limit", "objective": None})
        return SimpleNamespace(returncode=0)

    monkeypatch.setattr(runner.subprocess, "run", child)
    assert runner.run(args) == 0
    assert os.environ.get("GRB_LICENSE_FILE") == parent_license
    assert json.loads((output/"terminal.json").read_bytes())["summary"]["objective"] is None
    with pytest.raises(FileExistsError):
        runner.run(args)
    assert len(calls) == 1
