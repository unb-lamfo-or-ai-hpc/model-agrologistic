"""Metadata inspection cannot imply native or license acceptance."""

import sys
from pathlib import Path

import pytest

from scripts import check_s1q_environment as probe


def test_metadata_ready_does_not_open_native_engine_or_license(monkeypatch):
    monkeypatch.setattr(probe.importlib.metadata, "version", lambda name: (
        "14.0.0" if name == "gurobipy" else "PUBLIC_TEST"))
    result = probe.inventory(Path(sys.prefix))
    assert result["status"] == "metadata_ready_native_compute_check_pending"
    assert result["native_imports"] == result["optimizer_calls"] == 0
    assert result["license_session_opened"] is False
    assert result["environment_modified"] is False


@pytest.mark.parametrize("fault", ["version", "missing_package", "prefix"])
def test_wrong_version_missing_dependency_or_interpreter_rejects(monkeypatch, tmp_path, fault):
    def version(name):
        if fault == "missing_package" and name == "psutil":
            raise probe.importlib.metadata.PackageNotFoundError(name)
        if name == "gurobipy":
            return "13.0.3" if fault == "version" else "14.0.0"
        return "PUBLIC_TEST"

    monkeypatch.setattr(probe.importlib.metadata, "version", version)
    result = probe.inventory(tmp_path if fault == "prefix" else Path(sys.prefix))
    assert result["status"] == "metadata_rejected"
    assert result["license_session_opened"] is False


def test_probe_guard_refuses_native_import_and_process_events():
    guard = probe.MetadataOnlyGuard()
    with pytest.raises(RuntimeError, match="Native imports"):
        guard.find_spec("gurobipy")
    with pytest.raises(RuntimeError, match="Child execution"):
        guard.audit("subprocess.Popen", ())
    assert guard.native_import_attempts == guard.execution_attempts == 1
