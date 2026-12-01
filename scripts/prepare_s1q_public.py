"""Prepare an inert S1-Q manifest and check literal witnesses; never run a solver."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import platform
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


def prepare(output):
    from scripts.no_solver_guard import NoSolverGuard

    platform.uname()
    guard = NoSolverGuard()
    guard.install()
    from scripts.s1q_public_controls import (
        EXPECTED_OBJECTIVES,
        catalog,
        guarded_witness,
        witness,
    )
    from src.logic.mathematical_contract import canonical_hash
    from src.logic.native_effective import (
        finish_effective_result,
        prepare_effective_native,
        reference_solver_config,
    )
    from src.logic.parametric_scenarios import source_identity

    source = source_identity()
    controls = catalog()
    receipts = []
    for item in controls:
        name, mode = item["name"], item["mode"]
        positive = item["kind"] == "prospective_native_positive"
        data, cfg, result = (witness if positive else guarded_witness)(name, mode)
        if name == "changed_shipping_penalty":
            try:
                prepare_effective_native(data, cfg, reference_solver_config())
            except ValueError:
                report = {"status": "expected_preconstruction_rejection"}
            else:
                raise ValueError("Modified shipping penalty was not rejected.")
        else:
            context = prepare_effective_native(data, cfg, reference_solver_config())
            finish_effective_result(context, result)
            report = result.metadata["effective_validation"]
            expected = item["expected_validation_status"]
            if report["status"] != expected:
                raise ValueError("Unexpected independent validation: " + item["id"])
            if positive and not math.isclose(
                result.objective_value, float(EXPECTED_OBJECTIVES[name]),
                rel_tol=1e-10, abs_tol=1e-6,
            ):
                raise ValueError("Analytical cost target differs: " + item["id"])
            zero_expected = item["expected_zero_witness"]
            if zero_expected is not None and (
                report["s1i_zero_penalties"]["satisfactory"] is not zero_expected
            ):
                raise ValueError("The declared zero/nonzero witness classification differs.")
        receipts.append({
            "control_id": item["id"], "status": "accepted_preparation_assertion",
            "validation_status": report["status"],
            "validation_sha256": canonical_hash(report),
            "native_status": None, "native_objective": None,
            "evidence_kind": "analytical_witness_or_validator_fault_not_native_result",
        })
        print("Verified preparation only: " + item["id"], flush=True)
    if source != source_identity() or guard.blocked:
        raise ValueError("Source drift or forbidden execution/import attempt.")
    directory = Path(output)
    directory.mkdir(parents=True, exist_ok=False)
    plan = {
        "schema": "agrologistic-s1q-public-preparation-v1",
        "status": "prepared_non_executable_pending_native_admission",
        "source_sha256": source,
        "controls": controls,
        "native_control_count_proposed": 16,
        "non_native_guard_count": 16,
        "execution_authorized": False,
        "native_worker_present": False,
        "native_entrypoint": None,
        "proposal_only_limits": {
            "TimeLimit_seconds_per_native_control": 60,
            "parent_wall_seconds": 2700,
            "variables_per_model": 256, "linear_rows_per_model": 512,
            "indicators_per_model": 64, "sequential_workers": 1,
        },
        "native_defaults_reference": {"Method": -1, "Threads": 0},
        "MIPGap_and_Seed": "leave at native defaults",
        "scientific_TimeLimit_seconds_unchanged": 28800,
        "license": "not accessed; future child-only selection requires its own admission",
        "private_data_or_h215": False,
        "old_v4_qualification_transferred": False,
        "qualification_accepted": False,
        "required_future_native_evidence": [
            "new source-bound admission reviewed before engine import",
            "literal public fixtures only, never private inputs or h215",
            "source and fixture hashes verified before and after",
            "Gurobi14 version and default-parameter readback",
            "one owned model and disposal per native control",
            "independent dense-vector, activation, mass and cost validation",
            "observed native results distinct from analytical witnesses",
            "no automatic retry and preserved partial/failure receipts",
            "child-only license selection without reading or copying license contents",
        ],
    }
    report = {
        "schema": "agrologistic-s1q-preparation-check-v1", "status": "accepted",
        "source_sha256": source, "controls": receipts,
        "optimizer_calls": 0, "native_models_allocated": 0,
        "native_import_attempts": guard.import_blocks,
        "forbidden_execution_attempts": guard.execution_blocks,
        "scope": "Preparation/analytical witnesses only, not numerical qualification",
    }
    for name, value in (("plan.json", plan), ("preparation-check.json", report)):
        (directory / name).write_text(
            json.dumps(value, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    pins = {str(p.relative_to(ROOT)).replace("\\", "/"):
            hashlib.sha256(p.read_bytes()).hexdigest() for p in (
                ROOT / "scripts/s1q_public_controls.py", Path(__file__),
                ROOT / "src/logic/mvp3_s1i.py", ROOT / "src/logic/native_effective.py",
                ROOT / "src/logic/optimization_gurobipy_stochastic.py",
                ROOT / "src/logic/solution_validation.py",
            )}
    manifest = {
        "source_sha256": source, "preparation_sources": pins,
        "files": {p.name: hashlib.sha256(p.read_bytes()).hexdigest()
                  for p in sorted(directory.iterdir())},
        "execution_authorized": False, "native_worker_present": False,
    }
    (directory / "manifest.json").write_text(
        json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": report["status"], "preparation_assertions": len(receipts),
                      "native_calls": 0, "source_sha256": source}))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True, type=Path)
    prepare(parser.parse_args().output)
