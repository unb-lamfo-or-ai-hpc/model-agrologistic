"""Revalidate an existing consumed S1-Q claim without modifying or restarting it.

The original frozen runtime supplies input/vector validation. This independent
collector corrects only tuple/list comparison across JSON serialization.
"""

from __future__ import annotations

import argparse
import importlib
import json
import platform
import sys
from pathlib import Path


def wire_bytes(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def audit(runtime, claim, plan_sha256):
    """No engine import or solve; compare complete serialized guard evidence."""
    claim, plan = runtime.verify_plan(claim, plan_sha256)
    original_files = {p.name: runtime.sha(p.read_bytes())
                      for p in claim.iterdir() if p.is_file()}
    terminal = runtime.read(claim / "terminal.json")
    start = runtime.read(claim / "started.json")
    owned = runtime.read(claim / "worker-started.json")
    report = runtime.read(claim / "worker-result.json")
    for record in (terminal, start, owned, report):
        if record.get("plan_sha256") != plan_sha256:
            raise ValueError("Original receipt plan binding differs.")
    if (terminal.get("claim_consumed") is not True or terminal.get("worker_returncode") != 0
            or terminal.get("status") != "rejected"
            or terminal.get("parent_error_class") != "ValueError"
            or terminal.get("worker_failure_sha256") is not None
            or (claim / "worker-failure.json").exists()
            or owned.get("parent_pid") != start.get("parent_pid")
            or report.get("status") != "accepted"
            or report.get("native_models") != 16 or report.get("non_native_guards") != 16
            or report.get("owned_environment_disposed") is not True
            or report.get("production_or_license_capacity_qualified") is not False
            or report.get("new_hpc_jobs") != 0
            or not report.get("engine_code")
            or report["engine_code"] != runtime.engine_fingerprint()
            or report.get("python_sha256") != runtime.sha(Path(sys.executable).read_bytes())):
        raise ValueError("Existing worker evidence is incomplete or changed.")
    rows = report.get("records", [])
    controls = {item["id"]: item for item in plan["controls"]}
    if len(rows) != 32 or {row["id"] for row in rows} != set(controls):
        raise ValueError("Existing control inventory differs.")
    receipts, mismatches = [], []
    for row in rows:
        item = controls[row["id"]]
        path = claim / (row["id"] + ".json")
        record = runtime.read(path)
        if (runtime.sha(path.read_bytes()) != row["sha256"]
                or record.get("control") != item or record.get("accepted") is not True):
            raise ValueError("Original public control receipt binding differs.")
        receipt = {"id": item["id"], "kind": item["kind"], "sha256": row["sha256"]}
        if item["kind"] == "prospective_native_positive":
            result = runtime.restore_result(record["result"])
            if not runtime.accept_native(item, result, record["phases"]):
                raise ValueError("Independent original native vectors rejected.")
            receipt.update(
                status=result.status, objective=result.objective_value,
                runtime_seconds=result.runtime_seconds,
                matrix=record["phases"]["matrix"],
                parameter_audit=result.metadata["effective_native_parameters"],
                zero_penalties=result.metadata["effective_validation"]["s1i_zero_penalties"][
                    "satisfactory"])
        else:
            expected = runtime.assert_analytical(item)
            if record.get("native_calls") != 0 or wire_bytes(record.get("validation")) != (
                wire_bytes(expected)
            ):
                raise ValueError("Complete serialized guard evidence differs.")
            if record["validation"] != expected:
                mismatches.append(item["id"])
            receipt.update(native_calls=0, validation_status=record["validation"]["status"])
        receipts.append(receipt)
    runtime.verify_plan(claim, plan_sha256)
    if original_files != {p.name: runtime.sha(p.read_bytes())
                          for p in claim.iterdir() if p.is_file()}:
        raise ValueError("Original claim changed during independent collection.")
    return {
        "schema": "agrologistic-s1q-readonly-return-audit-v1",
        "status": "accepted_by_independent_readonly_revalidation",
        "original_terminal_status_preserved": terminal["status"],
        "original_terminal": terminal, "original_file_sha256": original_files,
        "plan_sha256": plan_sha256, "source_sha256": plan["source_sha256"],
        "controls": receipts, "native_controls_revalidated": 16, "guard_controls_revalidated": 16,
        "json_roundtrip_equality_failures_in_original_collector": mismatches,
        "root_cause": "Python tuple/list equality after JSON round trip; complete wire bytes agree",
        "claim_consumed": True, "claim_unchanged": True,
        "engine_imported_or_optimizer_called_by_audit": False,
        "new_native_runs": 0, "new_hpc_jobs": 0, "production_admission": False,
        "scope": "Original Windows public observations only; not NPAD or scientific qualification",
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--claim", type=Path, required=True)
    parser.add_argument("--plan-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        if args.output.exists() or args.output.resolve().is_relative_to(args.claim.resolve()):
            raise ValueError("Use a new evidence file outside the original claim.")
        if any(name == "src" or name.startswith("src.") or name.startswith(
            "scripts.qualify_s1q_native") for name in sys.modules
        ):
            raise ValueError("Use a fresh isolated interpreter for frozen runtime inspection.")
        sys.path.insert(0, str(args.claim.resolve() / "source"))
        platform.uname()
        from scripts.no_solver_guard import NoSolverGuard

        guard = NoSolverGuard()
        guard.install()
        runtime = importlib.import_module("scripts.qualify_s1q_native")
        report = audit(runtime, args.claim, args.plan_sha256)
        if guard.blocked:
            raise ValueError("Audit attempted a native import or execution.")
        import hashlib

        report["audit_script_sha256"] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
        report["barrier"] = {"native_import_attempts": guard.import_blocks,
                             "forbidden_execution_attempts": guard.execution_blocks}
        with args.output.open("x", encoding="utf-8") as stream:
            stream.write(json.dumps(report, indent=2, allow_nan=False) + "\n")
        print(json.dumps({"status": report["status"], "native_controls_revalidated": 16,
                          "guard_controls_revalidated": 16, "claim_unchanged": True,
                          "new_native_runs": 0, "barrier": report["barrier"]}))
        return 0
    except Exception as exc:
        print(json.dumps({"status": "rejected", "error_class": type(exc).__name__}))
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
