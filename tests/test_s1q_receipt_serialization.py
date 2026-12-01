"""Canonical JSON equality fixes representation, never numerical validation."""

import json

import pytest

from scripts.audit_s1q_native_return import wire_bytes
from scripts.qualify_s1q_native import encoded, require_execution_host


def test_nested_tuple_diagnostics_roundtrip_without_changing_wire_evidence():
    original = {"penalty_vector": {"static": [("scenario", "PUBLIC_W", "t", 0.0)]}}
    stored = json.loads(encoded(original))
    assert stored != original
    assert encoded(stored) == encoded(original) == wire_bytes(original) == wire_bytes(stored)


@pytest.mark.parametrize("replacement", [1.0, -1.0, "0.0", None, False, [], {}])
def test_wire_equality_never_hides_changed_values_or_types(replacement):
    assert wire_bytes({"value": 0.0}) != wire_bytes({"value": replacement})


@pytest.mark.parametrize("value", [float("nan"), float("inf"), float("-inf")])
def test_nonfinite_guard_evidence_is_rejected(value):
    with pytest.raises(ValueError):
        wire_bytes({"value": value})


def test_linux_compute_affinity_admission_and_windows_preparation():
    require_execution_host(platform_name="win32", environment={})
    require_execution_host(platform_name="linux", affinity_cpus=4, environment={
        "SLURM_JOB_ID": "12345", "SLURM_STEP_ID": "0", "SLURM_CPUS_PER_TASK": "4"})


@pytest.mark.parametrize("environment,affinity", [
    ({}, 4),
    ({"SLURM_JOB_ID": "123", "SLURM_STEP_ID": "batch", "SLURM_CPUS_PER_TASK": "4"}, 4),
    ({"SLURM_JOB_ID": "123", "SLURM_STEP_ID": "0", "SLURM_CPUS_PER_TASK": "8"}, 8),
    ({"SLURM_JOB_ID": "123", "SLURM_STEP_ID": "0", "SLURM_CPUS_PER_TASK": "4"}, 8),
])
def test_linux_login_unbounded_or_unbound_execution_refuses(environment, affinity):
    with pytest.raises(ValueError, match="compute|allocation"):
        require_execution_host(platform_name="linux", environment=environment,
                               affinity_cpus=affinity)
