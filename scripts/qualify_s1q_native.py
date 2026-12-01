"""Freeze/check/collect S1-Q public software evidence; execution is a separate action.

No input-file, scientific campaign, scheduler or retry interface is provided.
The execute action consumes a new claim before starting its one owned worker.
"""

from __future__ import annotations

import argparse
import importlib.metadata
import json
import math
import os
import platform
import secrets
import subprocess
import sys
import time
from dataclasses import asdict
from datetime import UTC, datetime
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from scripts.qualify_mvp3_native import (  # noqa: E402
    encoded,
    full_default_audit,
    read,
    restore_result,
    sha,
    worker_environment,
    write_new,
)
from scripts.s1q_public_controls import (  # noqa: E402
    EXPECTED_OBJECTIVES,
    catalog,
    guarded_witness,
    public_case,
    witness,
)
from src.logic.native_effective import (  # noqa: E402
    finish_effective_result,
    prepare_effective_native,
    reference_solver_config,
)
from src.logic.parametric_scenarios import source_identity  # noqa: E402
from src.logic.s1q_public_admission import (  # noqa: E402
    public_config,
    public_control_scope,
)

ACK = "S1Q_PUBLIC_ONLY_16_NATIVE_16_GUARDS_ONCE_NO_H215_HPC_MERGE"
SCHEMA = "agrologistic-s1q-native-public-v1"
LIMITS = {"controls": 32, "models": 16, "native_seconds_each": 60,
          "wall_seconds": 2700, "workers": 1, "variables": 256,
          "linear_rows": 512, "indicators": 64, "Method": -1, "Threads": 0,
          "linux_allocated_cpus": 4}
SCRIPTS = (
    "scripts/qualify_s1q_native.py", "scripts/qualify_mvp3_native.py",
    "scripts/s1q_public_controls.py", "scripts/no_solver_guard.py",
)


def source_files(root):
    return sorted({p.relative_to(root).as_posix() for p in (root / "src").rglob("*.py")}
                  | set(SCRIPTS))


def snapshot(root):
    result = {}
    for name in source_files(root):
        path = root / name
        if path.is_symlink() or not path.resolve().is_relative_to(root.resolve()):
            raise ValueError("Regular source files inside the runtime root are required.")
        result[name] = path.read_bytes()
    return result


def assert_analytical(item):
    """Check manual witnesses and validator faults; never claim native evidence."""
    positive = item["kind"] == "prospective_native_positive"
    data, cfg, result = (witness if positive else guarded_witness)(item["name"], item["mode"])
    if item["name"] == "changed_shipping_penalty":
        try:
            prepare_effective_native(data, cfg, reference_solver_config())
        except ValueError:
            return {"status": "expected_preconstruction_rejection"}
        raise ValueError("A modified shipping penalty escaped preconstruction validation.")
    context = prepare_effective_native(data, cfg, reference_solver_config())
    finish_effective_result(context, result)
    report = result.metadata["effective_validation"]
    if report["status"] != item["expected_validation_status"]:
        raise ValueError("Independent validation classification differs.")
    if item["expected_zero_witness"] is not None and (
        report["s1i_zero_penalties"]["satisfactory"] is not item["expected_zero_witness"]
    ):
        raise ValueError("Aggregate penalty witness classification differs.")
    if positive and not math.isclose(result.objective_value,
                                    float(EXPECTED_OBJECTIVES[item["name"]]),
                                    rel_tol=1e-10, abs_tol=1e-6):
        raise ValueError("Manual analytical objective differs.")
    return report


def analytical_checks():
    return [{"id": item["id"], "accepted": True, "validation": assert_analytical(item),
             "evidence_kind": "manual_witness_or_validator_fault_no_optimizer"}
            for item in catalog()]


def prepare(output, license_file):
    """Copy current bytes, including uncommitted implementation; never label them a commit."""
    license_path = Path(license_file)
    if not license_path.is_absolute():
        raise ValueError("An absolute child-only license path is required.")
    files = snapshot(ROOT)
    checks = analytical_checks()
    if files != snapshot(ROOT):
        raise ValueError("Source changed during preparation.")
    output = Path(output).absolute()
    if output.is_symlink():
        raise ValueError("A new regular claim directory is required.")
    output.mkdir(parents=True, exist_ok=False)
    source = output / "source"
    for name, raw in files.items():
        target = source / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(raw)
    plan = plan_record(files, str(license_path))
    write_new(output / "plan.json", plan)
    write_new(output / "preparation-check.json", {
        "status": "accepted", "controls": checks, "native_imports_or_calls": 0})
    manifest = {"status": "prepared_not_executed", "plan_sha256": sha(encoded(plan)),
                "source_sha256": plan["source_sha256"], "claim": str(output),
                "controls": 32, "prospective_native_models": 16, "non_native_guards": 16,
                "execution_authorized": False}
    write_new(output / "manifest.json", manifest)
    return manifest


def plan_record(files, license_path):
    """Portable deterministic plan; preparing a Linux preview never probes its license."""
    return {"schema": SCHEMA, "controls": catalog(), "limits": dict(LIMITS),
            "files": {name: sha(raw) for name, raw in files.items()},
            "source_sha256": source_identity(),
            "source_basis": "frozen_working_tree_bytes_not_a_claim_of_committed_HEAD",
            "license_selection": {"source": "explicit_local_file", "path": license_path},
            "execution_authorized": False, "private_inputs": False,
            "scientific_admission": False, "historical_v4_acceptance_transferred": False}


def verify_plan(claim, plan_sha256):
    claim = Path(claim).absolute()
    if claim.is_symlink() or not claim.is_dir():
        raise ValueError("Regular prepared claim required.")
    raw = (claim / "plan.json").read_bytes()
    if sha(raw) != plan_sha256:
        raise ValueError("Plan digest differs.")
    plan = json.loads(raw)
    if (plan.get("schema") != SCHEMA or plan.get("limits") != LIMITS
            or plan.get("controls") != catalog() or plan.get("execution_authorized") is not False
            or plan.get("private_inputs") is not False
            or plan.get("scientific_admission") is not False
            or plan.get("historical_v4_acceptance_transferred") is not False):
        raise ValueError("Frozen public admission contract differs.")
    selection = plan.get("license_selection", {})
    if (set(selection) != {"source", "path"} or selection["source"] != "explicit_local_file"
            or not Path(selection["path"]).is_absolute()):
        raise ValueError("Explicit child-only license selection required.")
    source = (claim / "source").resolve()
    if ROOT.resolve() != source or set(plan["files"]) != set(source_files(source)):
        raise ValueError("Use the frozen capsule script with its complete source inventory.")
    for name, digest in plan["files"].items():
        key = PurePosixPath(name)
        path = source.joinpath(*key.parts)
        if (key.is_absolute() or ".." in key.parts or path.is_symlink()
                or not path.resolve().is_relative_to(source) or sha(path.read_bytes()) != digest):
            raise ValueError("Frozen source identity differs.")
    if source_identity() != plan["source_sha256"]:
        raise ValueError("Scientific implementation fingerprint differs.")
    return claim, plan


def check(claim, plan_sha256):
    claim, plan = verify_plan(claim, plan_sha256)
    controls = analytical_checks()
    verify_plan(claim, plan_sha256)
    return {"status": "checked_not_executed", "controls": len(controls),
            "source_sha256": plan["source_sha256"], "native_calls": 0,
            "claim_consumed": (claim / "started.json").exists()}


def matrix_bounds(model):
    model.update()
    size = {"variables": int(model.NumVars), "linear_rows": int(model.NumConstrs),
            "indicators": int(model.NumGenConstrs)}
    if any(value < 0 or value > LIMITS[key] for key, value in size.items()):
        raise ValueError("Public native matrix exceeds its pre-optimize admission budget.")
    if not size["variables"] or not size["linear_rows"]:
        raise ValueError("An empty native matrix is not a qualification control.")
    return size


def accept_native(item, result, phase_receipt):
    """Revalidate exported vectors, objective, scope, defaults and disposal independently."""
    data, cfg = public_case(item["name"], item["mode"])
    lifecycle = result.metadata.get("native_model_lifecycle", [])
    audit = result.metadata.get("effective_native_parameters", {}).get(
        "full_public_default_audit", {})
    size = phase_receipt.get("matrix", {})
    if (result.status != "optimal" or not result.has_solution
            or result.metadata.get("gurobi_status_code") != 2
            or not math.isclose(result.objective_value, float(EXPECTED_OBJECTIVES[item["name"]]),
                                rel_tol=1e-8, abs_tol=1e-5)
            or len(lifecycle) != 1 or lifecycle[0].get("status") != "disposed"
            or phase_receipt.get("phases") != ["native_ready", "optimization", "export_validation"]
            or set(size) != {"variables", "linear_rows", "indicators"}
            or any(type(v) is not int or v < 0 or v > LIMITS[k] for k, v in size.items())
            or size["variables"] == 0 or size["linear_rows"] == 0
            or audit.get("checked", 0) < 100
            or audit.get("nondefaults") != ["OutputFlag", "TimeLimit"]):
        return False
    parameters = result.metadata.get("effective_native_parameters", {})
    if (parameters.get("gurobi_version", [])[:2] != [14, 0]
            or parameters.get("configured") != {"Method": -1, "Threads": 0, "TimeLimit": 60}):
        return False
    finish_effective_result(prepare_effective_native(data, cfg, reference_solver_config()), result)
    return (result.metadata["effective_validation"]["status"] == "accepted"
            and result.metadata["effective_dense_coverage"]["status"] == "accepted"
            and result.metadata["effective_validation"]["s1i_zero_penalties"]["satisfactory"]
            is item["expected_zero_witness"])


def engine_fingerprint():
    distribution = importlib.metadata.distribution("gurobipy")
    files = {str(p): sha(distribution.locate_file(p).read_bytes())
             for p in distribution.files or ()
             if str(p).endswith((".py", ".pyd", ".dll", ".so"))}
    if not files:
        raise ValueError("Native engine code inventory unavailable.")
    return files


def import_native_api():
    """Late import seam, reached only by the explicitly admitted owned worker."""
    import gurobipy as gp

    return gp


def run_worker(claim, plan, state):
    """Only this function imports/starts the engine, after the one-use parent receipt."""
    state["phase"] = "guard_controls"
    records = []
    for item in plan["controls"]:
        if item["kind"] != "non_native_guard":
            continue
        record = {"control": item, "accepted": True, "validation": assert_analytical(item),
                  "native_calls": 0, "evidence_kind": "validator_fault_not_native_infeasibility"}
        path = claim / (item["id"] + ".json")
        write_new(path, record)
        records.append({"id": item["id"], "sha256": sha(path.read_bytes())})
        state["receipts"] = len(records)
    state["phase"] = "native_import"
    gp = import_native_api()

    from src.logic import optimization_gurobipy_stochastic as core
    from src.logic.optimization_gurobipy import solve_model_gurobipy

    state["phase"] = "native_version"
    if tuple(gp.gurobi.version()) != (14, 0, 0):
        raise ValueError("Existing Gurobi 14.0.0 required.")
    engine_before = engine_fingerprint()
    state["phase"] = "owned_environment_start"
    with gp.Env(empty=True) as environment:
        environment.setParam("OutputFlag", 0)
        environment.start()
        original_audit = core.audit_reference_parameters

        def audited(model, api, config):
            result = original_audit(model, api, config)
            result["full_public_default_audit"] = full_default_audit(model, gp.GRB)
            return result

        core.audit_reference_parameters = audited
        try:
            for item in plan["controls"]:
                if item["kind"] != "prospective_native_positive":
                    continue
                state.update(phase="control_prepare", control_id=item["id"])
                data, cfg = public_case(item["name"], item["mode"])
                solver = public_config()
                phases = {"phases": []}

                def observed(phase, model, api, *, phases=phases):
                    sequence = ["native_ready", "optimization", "export_validation"]
                    if len(phases["phases"]) >= 3 or phase != sequence[len(phases["phases"])]:
                        raise ValueError("Only one optimization per public control is admitted.")
                    if phase == "native_ready":
                        phases["matrix"] = matrix_bounds(model)
                    phases["phases"].append(phase)
                    state["phase"] = phase

                with public_control_scope(data, cfg, solver):
                    result = solve_model_gurobipy(
                        data, cfg, solver, native_environment=environment,
                        native_phase_hook=observed)
                state["phase"] = "control_acceptance"
                accepted = accept_native(item, result, phases)
                path = claim / (item["id"] + ".json")
                write_new(path, {"control": item, "accepted": accepted, "phases": phases,
                                 "result": asdict(result),
                                 "evidence_kind": "observed_native_result"})
                records.append({"id": item["id"], "sha256": sha(path.read_bytes())})
                state["receipts"] = len(records)
                if not accepted:
                    raise ValueError("Native public qualification control rejected.")
        finally:
            core.audit_reference_parameters = original_audit
    state.update(phase="source_and_engine_recheck", control_id=None)
    verify_plan(claim, state["plan_sha256"])
    if engine_before != engine_fingerprint():
        raise ValueError("Native engine code changed during execution.")
    write_new(claim / "worker-result.json", {
        "status": "accepted", "records": records, "engine_code": engine_before,
        "python_sha256": sha(Path(sys.executable).read_bytes()),
        "plan_sha256": state["plan_sha256"], "native_models": 16, "non_native_guards": 16,
        "owned_environment_disposed": True,
        "production_or_license_capacity_qualified": False, "new_hpc_jobs": 0})


def worker(claim, plan_sha256, nonce):
    require_execution_host()
    claim, plan = verify_plan(claim, plan_sha256)
    start = read(claim / "started.json")
    if (start["parent_pid"] != os.getppid() or start["plan_sha256"] != plan_sha256
            or start["nonce_sha256"] != sha(nonce.encode())
            or os.environ.get("GRB_LICENSE_FILE") != plan["license_selection"]["path"]
            or (claim / "terminal.json").exists()):
        raise ValueError("An owned, admitted, not-yet-terminal qualification worker is required.")
    write_new(claim / "worker-started.json", {"plan_sha256": plan_sha256,
                                             "worker_pid": os.getpid(), "parent_pid": os.getppid()})
    state = {"plan_sha256": plan_sha256, "phase": "worker_start", "control_id": None,
             "receipts": 0}
    try:
        run_worker(claim, plan, state)
    except Exception as exc:
        code = getattr(exc, "errno", None) if type(exc).__module__.startswith("gurobipy") else None
        write_new(claim / "worker-failure.json", {
            **state, "error_class": type(exc).__name__,
            "native_error_code": code if type(code) is int else None,
            "exception_text_or_traceback_retained": False})
        raise


def verify_report(claim, plan):
    report = read(claim / "worker-result.json")
    rows = report.get("records", [])
    controls = {item["id"]: item for item in plan["controls"]}
    if (report.get("status") != "accepted" or report.get("plan_sha256") != sha(encoded(plan))
            or len(rows) != 32 or {r["id"] for r in rows} != set(controls)
            or report.get("native_models") != 16 or report.get("non_native_guards") != 16
            or report.get("owned_environment_disposed") is not True
            or not report.get("engine_code")
            or report["engine_code"] != engine_fingerprint()
            or report.get("python_sha256") != sha(Path(sys.executable).read_bytes())):
        raise ValueError("Incomplete or changed worker/engine evidence.")
    for row in rows:
        item = controls[row["id"]]
        path = claim / (row["id"] + ".json")
        record = read(path)
        if sha(path.read_bytes()) != row["sha256"] or record.get("control") != item:
            raise ValueError("Public control receipt binding differs.")
        if item["kind"] == "prospective_native_positive":
            accepted = accept_native(item, restore_result(record["result"]), record["phases"])
        else:
            accepted = (record.get("native_calls") == 0
                        and encoded(record.get("validation")) == encoded(assert_analytical(item)))
        if record.get("accepted") is not True or not accepted:
            raise ValueError("Independent collected public evidence rejected.")


def require_execution_host(*, platform_name=None, environment=None, affinity_cpus=None):
    """Linux public optimization requires a bound compute step, never a login shell."""
    if (platform_name or sys.platform) != "linux":
        return
    environment = os.environ if environment is None else environment
    job, step = environment.get("SLURM_JOB_ID", ""), environment.get("SLURM_STEP_ID", "")
    cpus = environment.get("SLURM_CPUS_PER_TASK", "")
    if not (job.isdecimal() and step.isdecimal() and cpus.isdecimal()
            and int(cpus) == LIMITS["linux_allocated_cpus"]):
        raise ValueError("Linux public execution requires a numeric bounded Slurm compute step.")
    if affinity_cpus is None:
        affinity_cpus = len(os.sched_getaffinity(0))
    if not 1 <= affinity_cpus <= int(cpus):
        raise ValueError("Compute affinity exceeds the public allocation; do not start the engine.")


def execute(claim, plan_sha256, acknowledgement):
    if acknowledgement != ACK:
        raise ValueError("Separate explicit public-only execution acknowledgement required.")
    require_execution_host()
    claim, plan = verify_plan(claim, plan_sha256)
    if sys.version_info[:2] != (3, 13) or importlib.metadata.version("gurobipy") != "14.0.0":
        raise ValueError("Use the existing Python 3.13 / Gurobi 14.0.0 environment.")
    environment = worker_environment(plan)
    nonce = secrets.token_hex(24)
    clock = time.monotonic()
    write_new(claim / "started.json", {
        "plan_sha256": plan_sha256, "parent_pid": os.getpid(),
        "started_at_utc": datetime.now(UTC).isoformat(), "nonce_sha256": sha(nonce.encode())})
    status, returncode, error = "rejected", None, None
    try:
        completed = subprocess.run(
            [sys.executable, "-X", "utf8", "-B", "-I", str(Path(__file__).resolve()), "worker",
             "--claim", str(claim), "--plan-sha256", plan_sha256, "--nonce", nonce],
            timeout=LIMITS["wall_seconds"], stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL, env=environment)
        returncode = completed.returncode
        verify_plan(claim, plan_sha256)
        if returncode == 0:
            verify_report(claim, plan)
            status = "accepted"
    except subprocess.TimeoutExpired:
        status = "owned_worker_wall_timeout"
    except Exception as exc:
        error = type(exc).__name__
    finally:
        failure = claim / "worker-failure.json"
        write_new(claim / "terminal.json", {
            "status": status, "plan_sha256": plan_sha256, "worker_returncode": returncode,
            "parent_error_class": error, "claim_consumed": True,
            "worker_failure_sha256": sha(failure.read_bytes()) if failure.is_file() else None,
            "finished_at_utc": datetime.now(UTC).isoformat(),
            "wall_elapsed_seconds": time.monotonic() - clock,
            "production_admission": False, "new_hpc_jobs": 0})
    return {"status": status, "claim_consumed": True, "production_admission": False}


def collect(claim, plan_sha256):
    claim, plan = verify_plan(claim, plan_sha256)
    terminal = read(claim / "terminal.json")
    start = read(claim / "started.json")
    if (terminal.get("plan_sha256") != plan_sha256 or start.get("plan_sha256") != plan_sha256
            or terminal.get("claim_consumed") is not True):
        raise ValueError("One-use terminal plan binding differs.")
    digest = terminal.get("worker_failure_sha256")
    if digest is not None and sha((claim / "worker-failure.json").read_bytes()) != digest:
        raise ValueError("Worker failure receipt differs.")
    if terminal["status"] == "accepted":
        verify_report(claim, plan)
    return terminal


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("prepare", "check", "execute", "collect", "worker"))
    parser.add_argument("--output", type=Path)
    parser.add_argument("--license-file", type=Path)
    parser.add_argument("--claim", type=Path)
    parser.add_argument("--plan-sha256")
    parser.add_argument("--ack")
    parser.add_argument("--nonce")
    args = parser.parse_args(argv)
    try:
        if args.action in {"prepare", "check", "collect"}:
            from scripts.no_solver_guard import NoSolverGuard

            platform.uname()
            guard = NoSolverGuard()
            guard.install()
        else:
            guard = None
        if args.action == "prepare":
            result = prepare(args.output, args.license_file)
        elif args.license_file is not None or args.output is not None:
            raise ValueError("Freeze output and license selection at preparation only.")
        elif args.action == "check":
            result = check(args.claim, args.plan_sha256)
        elif args.action == "execute":
            result = execute(args.claim, args.plan_sha256, args.ack)
        elif args.action == "collect":
            result = collect(args.claim, args.plan_sha256)
        else:
            worker(args.claim, args.plan_sha256, args.nonce)
            return 0
        if guard is not None:
            if guard.blocked:
                raise ValueError("A preparation/check/collection action attempted execution.")
            result["no_solver_guard"] = {
                "native_import_attempts": guard.import_blocks,
                "forbidden_execution_attempts": guard.execution_blocks}
        print(json.dumps(result, allow_nan=False))
        return 0 if result["status"] in {
            "prepared_not_executed", "checked_not_executed", "accepted"} else 1
    except Exception as exc:
        # Do not emit engine startup messages, exception text, paths from tracebacks or secrets.
        print(json.dumps({"status": "rejected", "error_class": type(exc).__name__}))
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
