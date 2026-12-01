"""Pure source/plan binding checks on a synthetic minimal capsule."""

import json

import pytest

from scripts import qualify_s1q_native as runner


def minimal_capsule(tmp_path, monkeypatch):
    source = tmp_path / "source"
    names = ["src/public.py", *runner.SCRIPTS]
    for name in names:
        path = source / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("# synthetic public integrity test\n", encoding="utf-8")
    plan = {"schema": runner.SCHEMA, "controls": runner.catalog(), "limits": dict(runner.LIMITS),
            "execution_authorized": False, "private_inputs": False,
            "scientific_admission": False, "historical_v4_acceptance_transferred": False,
            "license_selection": {"source": "explicit_local_file", "path": str(tmp_path / "mock")},
            "source_sha256": "PUBLIC_TEST_SOURCE",
            "files": {name: runner.sha((source / name).read_bytes()) for name in names}}
    monkeypatch.setattr(runner, "ROOT", source)
    monkeypatch.setattr(runner, "source_identity", lambda: "PUBLIC_TEST_SOURCE")
    return tmp_path, source, plan


def test_complete_frozen_runtime_inventory_is_accepted_without_engine(tmp_path, monkeypatch):
    claim, _source, plan = minimal_capsule(tmp_path, monkeypatch)
    runner.write_new(claim / "plan.json", plan)
    directory, checked = runner.verify_plan(claim, runner.sha(runner.encoded(plan)))
    assert directory == claim
    assert checked == plan


@pytest.mark.parametrize("fault", [
    "source_bytes", "missing_file", "extra_file", "plan_digest", "limits", "catalog",
    "path_traversal", "foreign_runtime", "source_fingerprint", "relative_license",
    "execution_authorized", "private_inputs", "scientific_admission",
    "historical_v4_acceptance_transferred",
])
def test_capsule_faults_refuse_before_native_import(tmp_path, monkeypatch, fault):
    claim, source, plan = minimal_capsule(tmp_path, monkeypatch)
    if fault == "source_bytes":
        (source / "src/public.py").write_text("# drift\n")
    elif fault == "missing_file":
        (source / "src/public.py").unlink()
    elif fault == "extra_file":
        (source / "src/extra.py").write_text("# extra\n")
    elif fault == "limits":
        plan["limits"]["models"] = 17
    elif fault == "catalog":
        plan["controls"][0]["id"] = "PRIVATE_CASE_NOT_ALLOWED"
    elif fault == "path_traversal":
        plan["files"]["../outside.py"] = "public"
    elif fault == "foreign_runtime":
        monkeypatch.setattr(runner, "ROOT", tmp_path)
    elif fault == "source_fingerprint":
        monkeypatch.setattr(runner, "source_identity", lambda: "CHANGED")
    elif fault == "relative_license":
        plan["license_selection"]["path"] = "relative.lic"
    elif fault not in {"plan_digest"}:
        plan[fault] = True
    runner.write_new(claim / "plan.json", plan)
    digest = "incorrect" if fault == "plan_digest" else runner.sha(runner.encoded(plan))
    with pytest.raises((ValueError, FileNotFoundError)):
        runner.verify_plan(claim, digest)
    assert not (claim / "started.json").exists()
    assert json.loads((claim / "plan.json").read_text()) == plan
