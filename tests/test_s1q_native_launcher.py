"""Mocked launcher failure/accounting paths; all process and engine seams are replaced."""

import copy
import os
from types import SimpleNamespace

import pytest

from scripts import qualify_s1q_native as runner


def mocked_claim(tmp_path, monkeypatch):
    claim = tmp_path / "claim"
    claim.mkdir()
    plan = {"license_selection": {"source": "explicit_local_file", "path": "PUBLIC_LICENSE_PATH"}}
    # Launcher tests replace process/engine seams on every host. The real Linux
    # step/affinity requirements are exercised in test_s1q_receipt_serialization.
    monkeypatch.setattr(runner, "require_execution_host", lambda: None)
    monkeypatch.setattr(runner, "verify_plan", lambda *_: (claim, plan))
    monkeypatch.setattr(runner, "worker_environment", lambda *_: {"PUBLIC_TEST": "MOCK_ONLY"})
    monkeypatch.setattr(runner.importlib.metadata, "version", lambda *_: "14.0.0")
    return claim, plan


def test_missing_ack_never_consumes_claim_or_starts_process(tmp_path, monkeypatch):
    monkeypatch.setattr(runner, "verify_plan", lambda *_: pytest.fail("early admission"))
    monkeypatch.setattr(runner.subprocess, "run", lambda *_a, **_k: pytest.fail("process seam"))
    with pytest.raises(ValueError, match="acknowledgement"):
        runner.execute(tmp_path, "public", "wrong")
    assert not (tmp_path / "started.json").exists()


@pytest.mark.parametrize("outcome", ["rejected", "timeout", "accepted", "exception"])
def test_one_use_parent_preserves_terminal_on_all_mocked_outcomes(tmp_path, monkeypatch, outcome):
    claim, _ = mocked_claim(tmp_path, monkeypatch)
    calls = []

    def mock_process(argv, **kwargs):
        calls.append(argv)
        assert kwargs["timeout"] == 2700
        assert kwargs["env"] == {"PUBLIC_TEST": "MOCK_ONLY"}
        if outcome == "timeout":
            raise runner.subprocess.TimeoutExpired("public_mock", 2700)
        if outcome == "exception":
            raise OSError("synthetic exception text must never reach the receipt")
        return SimpleNamespace(returncode=0 if outcome == "accepted" else 1)

    monkeypatch.setattr(runner.subprocess, "run", mock_process)
    monkeypatch.setattr(runner, "verify_report", lambda *_: None)
    parent_before = copy.deepcopy(dict(os.environ))
    result = runner.execute(claim, "public", runner.ACK)
    assert dict(os.environ) == parent_before
    assert result["claim_consumed"] is True
    terminal = runner.read(claim / "terminal.json")
    assert terminal["status"] == {
        "rejected": "rejected", "timeout": "owned_worker_wall_timeout",
        "accepted": "accepted", "exception": "rejected"}[outcome]
    assert terminal["new_hpc_jobs"] == 0
    assert "synthetic exception text" not in (claim / "terminal.json").read_text()
    with pytest.raises(FileExistsError):
        runner.execute(claim, "public", runner.ACK)
    assert len(calls) == 1


def test_orphan_worker_refuses_before_engine_import(tmp_path, monkeypatch):
    claim, _ = mocked_claim(tmp_path, monkeypatch)
    runner.write_new(claim / "started.json", {
        "parent_pid": -1, "plan_sha256": "public", "nonce_sha256": runner.sha(b"test")})
    monkeypatch.setattr(runner, "run_worker", lambda *_: pytest.fail("orphan admitted"))
    with pytest.raises(ValueError, match="owned"):
        runner.worker(claim, "public", "test")


def test_child_license_selection_never_changes_parent_or_reads_contents(tmp_path, monkeypatch):
    license_path = tmp_path / "public.lic"
    license_path.write_text("SYNTHETIC_TEST_ONLY_NOT_A_LICENSE")
    plan = {"license_selection": {"source": "explicit_local_file", "path": str(license_path)}}
    monkeypatch.setenv("GRB_LICENSE_FILE", "PARENT_SENTINEL")
    monkeypatch.setattr(type(license_path), "read_bytes", lambda *_: pytest.fail("license read"))
    child = runner.worker_environment(plan)
    assert child["GRB_LICENSE_FILE"] == str(license_path)
    assert os.environ["GRB_LICENSE_FILE"] == "PARENT_SENTINEL"
