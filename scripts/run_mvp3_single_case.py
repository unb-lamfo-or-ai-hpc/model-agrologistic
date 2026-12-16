"""One human-invoked S1-I/P0 case with explicit calendar-order correction; no K sweep."""
from __future__ import annotations

import argparse
import hashlib
import importlib.metadata
import json
import os
import subprocess
import sys
import time
from dataclasses import asdict, fields
from datetime import UTC, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
ACK = "MVP3_ONE_SCIENTIFIC_CASE"
WALL_SECONDS = 43140
STO_K2_EFFECTIVE_SHA256 = "951ee1310f4b09dae80d643b3e27726953a55a1b398a4a07067799407a1dd4d1"
STO_K1_LEDGER_SHA256 = "94627fd7ea218d55e507a9b7c03c08159d4bdd7adaad908d62a5d34e5215a0b0"
STO_K1_SOURCE_SHA256 = "6426d1b705872d148955839005d95f4aff06b6d6992d1e435fe2e252474afe7b"


def write(path, value):
    with Path(path).open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(value, stream, allow_nan=False, indent=2)
        stream.write("\n")


def read(path):
    return json.loads(Path(path).read_bytes())


def event(output, phase):
    with (output / "events.jsonl").open("a", encoding="utf-8") as stream:
        stream.write(json.dumps({"phase": phase, "at_utc": datetime.now(UTC).isoformat()})+"\n")


def require_compute():
    if sys.platform != "linux" or not all(os.environ.get(name, "").isdecimal()
                                         for name in ("SLURM_JOB_ID", "SLURM_STEP_ID")):
        raise ValueError("Run one case in a numeric Linux Slurm compute step, not the login node.")
    if sys.version_info[:2] != (3, 13) or importlib.metadata.version("gurobipy") != "14.0.0":
        raise ValueError("Use the existing Python3.13/Gurobi14.0.0 environment.")


def case_state(request):
    """Use the next same-mode ledger entry or the pinned h215 STO/K2 replication."""
    from src.logic.mvp3_s1i import initial_state, next_K

    previous = request.get("previous_ledger")
    if request["K"] != 1 and previous is None:
        raise ValueError("K2..6 require this mode's preceding result ledger.")
    if request.get("sto_k2_replication"):
        if (
            (request["population"], request["mode"], request["K"]) != (215, "sto", 2)
            or request["expected_effective_input_sha256"] != STO_K2_EFFECTIVE_SHA256
            or request["resource_telemetry"] is not True
        ):
            raise ValueError("The replication is scoped to the pinned h215 STO/P0/K2 case.")
        return historical_sto_k1_state(previous)
    state = read(previous) if previous else initial_state()
    if next_K(state, request["mode"]) != request["K"]:
        raise ValueError("Not the next active K; satisfied/held/exhausted modes cannot run.")
    return state


def historical_sto_k1_state(path):
    """Read the exact historical STO K1 ledger admitted for the instrumented K2 replication."""
    from src.logic.mathematical_contract import canonical_hash

    raw = Path(path).read_bytes()
    if hashlib.sha256(raw).hexdigest() != STO_K1_LEDGER_SHA256:
        raise ValueError("Replication requires the original STO/P0/K1 ledger bytes.")
    state = json.loads(raw)
    payload = {key: value for key, value in state.items() if key != "sha256"}
    sto = state["modes"]["sto"]
    if (
        canonical_hash(payload) != state["sha256"]
        or state["source_sha256"] != STO_K1_SOURCE_SHA256
        or state["execution_authorized"] is not False
        or (sto["status"], sto["next_K"], sto["K_ref"]) != ("active", 2, None)
    ):
        raise ValueError("Historical STO/P0/K1 ledger seal or decision differs.")
    return state


def solve(output):
    """Only the owned child imports the native solver; license is child-local."""
    require_compute()
    request = read(output / "request.json")
    if not request.get("resource_telemetry"):
        return solve_case(output, request)
    from src.logic.model_config import SolverConfig
    from src.logic.resource_telemetry import CURRENT, ResourceSession

    session = ResourceSession(
        output / "resources", SolverConfig(resource_max_samples=20000), native_quality=True,
    )
    token = CURRENT.set(session)
    try:
        solve_case(output, request)
    except Exception as exc:
        session.finish("failed", exception=type(exc).__name__)
        raise
    else:
        session.finish("completed")
    finally:
        CURRENT.reset(token)


def solve_case(output, request):
    from src.logic.effective_baseline import load_bundle
    from src.logic.mvp3_chronology import chronological_baseline, require_calendar_order
    from src.logic.mvp3_s1i import KEY, prepare_case, record_result
    from src.logic.native_effective import reference_solver_config
    from src.logic.optimization_gurobipy import solve_model_gurobipy
    from src.logic.parametric_scenarios import source_identity
    from src.logic.resource_telemetry import phase

    if source_identity() != request["source_sha256"]:
        raise ValueError("Source changed after the manual start.")
    state = case_state(request)
    phase("load_inputs")
    event(output, "load_inputs")
    baseline, cfg = load_bundle(request["bundle"], request["population"], request["mode"])
    phase("derive_case")
    baseline, chronology = chronological_baseline(baseline, cfg)
    write(output / "chronology.json", chronology)
    event(output, "derive_case")
    data = prepare_case(baseline, cfg, K=request["K"], profile="P0")
    require_calendar_order(data)
    extension = data.metadata[KEY]
    expected = request.get("expected_effective_input_sha256")
    if expected is not None and extension["effective_input_sha256"] != expected:
        raise ValueError("Derived model input differs from the comparison case.")
    previous_input = state["modes"][cfg.mode]["baseline_input_sha256"]
    if previous_input is not None and previous_input != extension["source_input_sha256"]:
        raise ValueError("Baseline changed between K levels.")
    solver = reference_solver_config(log_file=str(output / "gurobi.log"))
    write(output / "case.json", {"case": extension, "model_config": asdict(cfg),
                                 "solver_config": asdict(solver)})
    started = time.monotonic()
    phase("native_setup")
    result = solve_model_gurobipy(
        data, cfg, solver, native_phase_hook=lambda phase, *_: event(output, phase))
    result.metadata["mvp3_chronology"] = chronology
    ledger = None
    if not request.get("sto_k2_replication"):
        phase("ledger")
        # The native entry has already validated these exact, unmodified vectors.
        ledger = record_result(state, data, cfg, result, revalidate=False)
    phase("write_outputs")
    # Avoid deepcopying millions of flow records merely to serialize the result.
    write(output / "result.json", {field.name: getattr(result, field.name)
                                   for field in fields(result)})
    if ledger is not None:
        write(output / "ledger.json", ledger)
    else:
        write(output / "replication.json", {
            "historical_sto_k1_job": 2305292,
            "historical_ledger_file_sha256": STO_K1_LEDGER_SHA256,
            "historical_ledger_source_sha256": state["source_sha256"],
            "replicated_sto_k2_job": 2306130,
            "replication_source_sha256": request["source_sha256"],
            "effective_input_sha256": extension["effective_input_sha256"],
            "reference_search_updated": False,
        })
    validation = result.metadata["effective_validation"]
    write(output / "summary.json", {
        "mode": cfg.mode, "profile": "P0", "K": request["K"],
        "chronology_sha256": chronology["sha256"],
        "corrected_baseline_input_sha256": chronology["corrected_input_sha256"],
        "status": result.status, "has_solution": result.has_solution,
        "objective": result.objective_value, "common_relative_gap": result.mip_gap,
        "objective_bound": result.metadata.get("objective_bound"),
        "independent_validation": validation["status"],
        "satisfactory": validation.get("s1i_zero_penalties", {}).get("satisfactory", False),
        "continuation": ledger["modes"][cfg.mode] if ledger is not None else None,
        "wall_seconds": time.monotonic()-started,
        "new_case_automatically_launched": False,
    })
    event(output, "collected")
    phase("outputs_written")


def run(args):
    if args.ack != ACK:
        raise ValueError("Explicit one-case acknowledgement required.")
    require_compute()
    bundle, license_path, output = (
        p.resolve() for p in (args.bundle, args.license_file, args.output))
    if not (bundle / "manifest.json").is_file() or not license_path.is_file():
        raise ValueError("Existing normalized bundle and license path required.")
    if output == bundle or output.is_relative_to(bundle):
        raise ValueError("Keep results outside the original input bundle.")
    from src.logic.mvp3_chronology import SCHEMA as chronology_schema
    from src.logic.parametric_scenarios import source_identity

    request = {"bundle": str(bundle), "population": args.population, "mode": args.mode,
               "input_derivation": chronology_schema,
               "K": args.K, "profile": "P0", "source_sha256": source_identity(),
               "previous_ledger": (
                   str(args.previous_ledger.resolve()) if args.previous_ledger else None),
               "started_at_utc": datetime.now(UTC).isoformat(),
               "allocation": {k: os.environ.get(k) for k in (
                   "SLURM_JOB_ID", "SLURM_STEP_ID", "SLURM_CPUS_PER_TASK", "SLURM_JOB_NODELIST")},
               "affinity_cpus": len(os.sched_getaffinity(0)),
               "native_time_limit_seconds": 28800, "wall_limit_seconds": WALL_SECONDS,
               "resource_telemetry": getattr(args, "resource_telemetry", False),
               "sto_k2_replication": getattr(args, "sto_k2_replication", False),
               "expected_effective_input_sha256": getattr(
                   args, "expected_effective_input_sha256", None
               )}
    case_state(request)
    output.mkdir(parents=True, exist_ok=False)
    write(output / "request.json", request)  # Existing output forbids another start.
    outcome = {"status": "execution_failed", "error_class": None}
    try:
        child = subprocess.run(
            [sys.executable, "-X", "utf8", "-I", "-B", str(Path(__file__).resolve()),
             "_solve", "--output", str(output)],
            env={**os.environ, "GRB_LICENSE_FILE": str(license_path)},
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=WALL_SECONDS,
        )
        outcome["worker_returncode"] = child.returncode
        if child.returncode == 0 and (output / "summary.json").is_file():
            summary = read(output / "summary.json")
            outcome["status"] = "collected"
            outcome["summary"] = summary
        elif (output / "worker-failure.json").is_file():
            outcome["worker_failure"] = read(output / "worker-failure.json")
    except subprocess.TimeoutExpired:
        outcome.update(status="worker_wall_timeout", error_class="TimeoutExpired")
    except Exception as exc:
        outcome["error_class"] = type(exc).__name__
    write(output / "terminal.json", outcome)
    print(json.dumps(outcome, allow_nan=False))
    return 0 if outcome["status"] == "collected" else 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    command = commands.add_parser("run")
    command.add_argument("--bundle", type=Path, required=True)
    command.add_argument("--license-file", type=Path, required=True)
    command.add_argument("--output", type=Path, required=True)
    command.add_argument("--mode", choices=("det", "sto"), required=True)
    command.add_argument("--population", type=int, choices=(215,), default=215)
    command.add_argument("--K", type=int, choices=range(1, 7), default=1)
    command.add_argument("--previous-ledger", type=Path)
    command.add_argument("--resource-telemetry", action="store_true")
    command.add_argument("--sto-k2-replication", action="store_true")
    command.add_argument("--expected-effective-input-sha256")
    command.add_argument("--ack", required=True)
    check = commands.add_parser("check-sto-k2-replication")
    check.add_argument("--previous-ledger", required=True, type=Path)
    worker = commands.add_parser("_solve", help=argparse.SUPPRESS)
    worker.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.action == "check-sto-k2-replication":
        case_state({
            "population": 215, "mode": "sto", "K": 2,
            "expected_effective_input_sha256": STO_K2_EFFECTIVE_SHA256,
            "previous_ledger": args.previous_ledger,
            "resource_telemetry": True, "sto_k2_replication": True,
        })
        print("STO_K2_REPLICATION_CHECKED; ORIGINAL_K1_LEDGER; NO_SOLVER")
        return 0
    try:
        if args.action == "_solve":
            try:
                solve(args.output.resolve())
            except Exception as exc:
                failure = {"error_class": type(exc).__name__}
                code = getattr(exc, "errno", None)
                if type(exc).__module__.startswith("gurobipy") and type(code) is int:
                    failure["native_error_code"] = code
                write(args.output / "worker-failure.json", failure)
                return 1
            return 0
        return run(args)
    except Exception as exc:
        print(json.dumps({"status": "refused", "error_class": type(exc).__name__}))
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
