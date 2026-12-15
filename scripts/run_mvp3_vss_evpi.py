"""Prepare, run one component, or report the optional h215 MVP3 VSS/EVPI study."""
from __future__ import annotations

import argparse
import json
import math
import os
import re
import subprocess
import sys
from dataclasses import fields, replace
from pathlib import Path
from time import perf_counter

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from scripts.mvp3_vss_evpi import (  # noqa: E402
    POPULATION,
    PROFILE,
    STUDY_SCHEMA,
    K,
    case_inputs,
    difference,
    finite,
    first_stage,
    input_id,
    interval,
    load_baseline,
    read,
    read_record,
    seal_record,
    select_ev,
    study_manifest,
    weighted_intervals,
    write,
)
from scripts.mvp3_vss_evpi_threads import ThreadTrace  # noqa: E402
from scripts.mvp3_vss_evpi_threads import summarize as summarize_threads  # noqa: E402
from src.logic.mathematical_contract import canonical_hash  # noqa: E402
from src.logic.parametric_scenarios import source_identity  # noqa: E402
from src.logic.run_integrity import file_sha256  # noqa: E402

ACK = "MVP3_ONE_VALUE_OF_INFORMATION_CASE"
WALL_SECONDS = 43140
COUNTED_STATUSES = {
    "OPTIMAL", "TIME_LIMIT", "NODE_LIMIT", "ITERATION_LIMIT", "WORK_LIMIT",
    "MEM_LIMIT", "SOLUTION_LIMIT", "INTERRUPTED", "USER_OBJ_LIMIT",
}


def runner_identity():
    names = ("run_mvp3_vss_evpi.py", "mvp3_vss_evpi.py", "mvp3_vss_evpi_threads.py")
    return canonical_hash({name: (ROOT / "scripts" / name).read_text(encoding="utf-8")
                           for name in names})


def load_study(path):
    study = read_record(path / "study.json")
    if (study["schema"], study["population"], study["profile"], study["K"]) != (
        STUDY_SCHEMA, POPULATION, PROFILE, K,
    ):
        raise ValueError("Unsupported study schema or scope.")
    return study


def entries(path, study, case, ev_sha=None):
    spec = study["cases"][case]
    records = [spec["archive"]] if "archive" in spec else []
    for attempt in sorted((path / case).glob("*/request.json")):
        parent = attempt.parent
        receipt = parent / "receipt.json"
        record = read_record(receipt if receipt.is_file() else attempt)
        if (
            (record["study_sha256"], record["component"], record["input_sha256"])
            != (study["sha256"], case, spec["input_sha256"])
        ):
            raise ValueError(f"Study or case differs: {attempt}")
        if record["ev_plan_sha256"] != ev_sha:
            continue
        if receipt.is_file():
            if file_sha256(parent / "result.json") != record["vector_sha256"]:
                raise ValueError(f"Vector integrity differs: {receipt}")
            records.append(record["evidence"])
        else:
            terminal = parent / "terminal.json"
            records.append({
                "source": {"attempt": parent.name},
                "status": read(terminal)["status"] if terminal.is_file() else "in_progress_or_lost",
                "native_status": None, "validation": None, "lower": None, "upper": None,
            })
    return records


def assemble_report(path, study):
    evidence = {name: entries(path, study, name) for name in study["cases"] if name != "eev"}
    ev = select_ev(evidence["ev"])
    ev_sha = canonical_hash(ev["plan"]) if ev else None
    evidence["eev"] = entries(path, study, "eev", ev_sha)
    bounds = {name: interval(rows) for name, rows in evidence.items()}
    ws = {
        spec["scenario"]: bounds[name]
        for name, spec in study["cases"].items() if spec["scenario"] is not None
    }
    bounds["ws"] = weighted_intervals(study["probabilities"], ws)
    metrics = {}
    for name, left, right in (("vss", "eev", "rp"), ("evpi", "rp", "ws")):
        enclosure = difference(bounds[left], bounds[right])
        lower, upper = enclosure["lower"], enclosure["upper"]
        if upper is not None and upper < -1e-5:
            status = "inconsistent_negative"
        elif lower is None or upper is None:
            status = "partial"
        elif lower > 1e-5:
            status = "positive"
        else:
            status = "includes_zero_within_tolerance"
        metrics[name] = {"interval_BRL": enclosure, "status": status}
    eev_infeasible = any(row["native_status"] == "INFEASIBLE" for row in evidence["eev"])
    if eev_infeasible:
        if bounds["eev"]["upper"] is not None:
            raise ValueError("A validated EEV incumbent contradicts a proof of infeasibility.")
        metrics["vss"]["status"] = "fixed_ev_plan_proven_infeasible"
    ev_exact = (
        ev is not None and bounds["ev"]["lower"] is not None
        and bounds["ev"]["lower"] == ev["upper"]
    )
    return {
        "study_sha256": study["sha256"],
        "det_equivalent_components": study["det_equivalent_components"],
        "objective_intervals_BRL": bounds,
        "metrics": metrics,
        "ev_plan_sha256": ev_sha,
        "ev_selection": "least_cost_validated_incumbent_then_plan_sha256",
        "vss_conditional_on_selected_ev_plan": not ev_exact if ev else None,
        "components_missing_validated_incumbent": [
            name for name, rows in evidence.items()
            if not any(row["upper"] is not None for row in rows)
        ],
        "evidence": {
            name: [{key: value for key, value in row.items() if key != "plan"} for row in rows]
            for name, rows in evidence.items()
        },
    }


def fix_investment(model, data, config, plan):
    """Apply bounds before optimize, with one fix for every investment variable."""
    if set(plan) != set(data.warehouses):
        raise ValueError("The EV investment does not cover the RP warehouse set.")
    expansion = [
        w for w in data.warehouses if config.allow_capacity_expansion
        and data.max_expand_capacity.get(w, 0.0) > 0.0
    ]
    bulk = [
        w for w in data.bulk_eligible_warehouses if config.allow_bulkification
        and w in plan and data.max_bulk_capacity.get(w, 0.0) > 0.0
    ]
    for warehouses, mappings in (
        (data.candidate_warehouses, (("open_candidate", "open"),
                                     ("candidate_capacity", "candidate_capacity"))),
        (expansion, (("expand_warehouse", "expand"), ("expand_capacity", "expansion_capacity"))),
        (bulk, (("bulkify_warehouse", "bulkify"), ("bulk_capacity", "bulk_capacity"))),
    ):
        for warehouse in warehouses:
            for native, key in mappings:
                variable = model.getVarByName(f"{native}[{warehouse}]")
                if variable is None:
                    raise ValueError(f"Expected investment variable missing: {native}/{warehouse}")
                variable.LB = variable.UB = plan[warehouse][key]
    model.update()


def check_fixed_plan(plan, observed):
    if observed.keys() != plan.keys() or any(
        not math.isclose(expected, observed[w][key], rel_tol=0, abs_tol=1e-5)
        for w, values in plan.items() for key, expected in values.items()
    ):
        raise ValueError("The returned EEV investment differs from its selected EV plan.")


def solve_worker(attempt):
    from scripts.run_mvp3_single_case import require_compute
    from src.logic.native_effective import reference_solver_config
    from src.logic.optimization_gurobipy import solve_model_gurobipy
    from src.logic.resource_telemetry import CURRENT, ResourceSession, phase

    require_compute()
    request = read_record(attempt / "request.json")
    if os.environ.get("MVP3_VSS_EVPI_WORKER") != request["sha256"]:
        raise ValueError("Start the worker through the explicit solve entry point.")
    if request["engine_sha256"] != source_identity():
        raise ValueError("The validated native source differs from the parent request.")
    if request["runner_sha256"] != runner_identity():
        raise ValueError("The optional runner source differs from the parent request.")
    solver = replace(reference_solver_config(log_file=str(attempt / "gurobi.log")),
                     resource_max_samples=20000)
    session = ResourceSession(attempt / "resources", solver, native_quality=True)
    token = CURRENT.set(session)
    try:
        write(attempt / "thread-clock.json", {"origin": session.started})
        phase("load_inputs")
        bundle = Path(request["bundle"])
        if file_sha256(bundle / "manifest.json") != request["bundle_manifest_sha256"]:
            raise ValueError("The normalized bundle differs from the study.")
        baseline, config = load_baseline(bundle, "sto")
        case = request["component"]
        phase("derive_case")
        data, config = case_inputs(baseline, config, case, request["scenario"])
        if input_id(data) != request["input_sha256"]:
            raise ValueError("The derived input differs from the sealed study.")
        plan = request["ev_plan"]

        def fix_at_native_ready(event, model, _grb):
            if event == "native_ready":
                fix_investment(model, data, config, plan)

        phase("native_setup")
        result = solve_model_gurobipy(
            data, config, solver, native_phase_hook=fix_at_native_ready if plan else None,
        )
        validation = result.metadata["effective_validation"]["status"]
        accepted = result.has_solution and validation == "accepted"
        native_status = result.metadata["gurobi_status_name"]
        upper = finite(result.objective_value) if accepted else None
        lower = finite(result.metadata.get("objective_bound"))
        if native_status not in COUNTED_STATUSES or (lower is not None and abs(lower) >= 1e100):
            lower = None
        decisions = first_stage(result.warehouse_decisions) if accepted else None
        if plan and accepted:
            check_fixed_plan(plan, decisions)
        phase("write_outputs")
        write(attempt / "result.json", {f.name: getattr(result, f.name) for f in fields(result)})
        evidence = {
            "source": {"attempt": attempt.name, "job": os.environ["SLURM_JOB_ID"],
                       "engine_sha256": request["engine_sha256"],
                       "runner_sha256": request["runner_sha256"]},
            "status": result.status, "native_status": native_status, "validation": validation,
            "upper": upper, "lower": lower, "relative_gap": result.mip_gap,
            "cost_breakdown_BRL": result.cost_breakdown if accepted else None,
            "objective_components": result.metrics.get("objective_values") if accepted else None,
        }
        if case == "ev" and decisions:
            evidence["plan"] = decisions
        write(attempt / "worker-result.json", evidence)
        phase("outputs_written")
    except Exception as exc:
        session.finish("failed", exception=type(exc).__name__)
        raise
    else:
        session.finish("completed")
    finally:
        CURRENT.reset(token)


def capture_attempt(attempt, request, license_file, sample_seconds):
    """Run a single child and retain partial logs and telemetry even after a timeout."""
    from scripts.summarize_mvp3_resources import summarize

    args = [
        sys.executable, "-X", "utf8", "-I", "-B", str(Path(__file__).resolve()),
        "_worker", "--attempt-dir", str(attempt),
    ]
    env = {**os.environ, "GRB_LICENSE_FILE": str(license_file),
           "MVP3_VSS_EVPI_WORKER": request["sha256"]}
    with (attempt / "worker.log").open("xb") as log:
        with subprocess.Popen(args, env=env, stdout=log, stderr=subprocess.STDOUT) as child:
            maximum = math.ceil(WALL_SECONDS / sample_seconds) + 1
            trace = ThreadTrace(attempt / "threads.jsonl", child.pid, sample_seconds, maximum)
            with trace:
                try:
                    child.wait(timeout=WALL_SECONDS)
                    status = "collected" if child.returncode == 0 else "worker_failed"
                except subprocess.TimeoutExpired:
                    child.kill()
                    child.wait()
                    status = "worker_wall_timeout"
                except KeyboardInterrupt:
                    child.kill()
                    child.wait()
                    status = "worker_interrupted"
                observed_until = perf_counter()
    try:
        resource_summary = summarize(attempt)
    except (OSError, ValueError, TypeError, KeyError) as exc:
        resource_summary = {"status": "partial", "postprocess_error": type(exc).__name__}
    write(attempt / "resource-summary.json", resource_summary)
    clock = attempt / "thread-clock.json"
    progress = attempt / "resources" / "solver_progress.csv"
    observations = {
        **trace.summary, "worker_observed_until": observed_until,
        "worker_returncode": child.returncode,
    }
    result = {
        **observations, "status": "unavailable", "phases": {},
    }
    if clock.is_file() and progress.is_file():
        try:
            result = summarize_threads(trace.file, progress, read(clock)["origin"], observations)
        except (ValueError, OSError, KeyError) as exc:
            result["postprocess_error"] = type(exc).__name__
    write(attempt / "thread-summary.json", result)
    return status


def run_case(args, path, study):
    from scripts.run_mvp3_single_case import require_compute

    if args.ack != ACK:
        raise ValueError("Explicit one-component acknowledgement required.")
    require_compute()
    if args.case not in study["cases"] or not re.fullmatch(
        r"[A-Za-z0-9][A-Za-z0-9_-]{0,63}", args.attempt,
    ):
        raise ValueError("Use a listed component and a new alphanumeric attempt name.")
    if not math.isfinite(args.thread_sample_seconds) or not 0.2 <= args.thread_sample_seconds <= 60:
        raise ValueError("Thread sampling interval must be between 0.2 and 60 seconds.")
    license_file = args.license_file.resolve(strict=True)
    if not license_file.is_file():
        raise ValueError("A Gurobi license file is required.")
    spec = study["cases"][args.case]
    if "archive" in spec:
        raise ValueError("This component already has a matching accepted archive.")
    plan = None
    if args.case == "eev":
        chosen = select_ev(entries(path, study, "ev"))
        if chosen is None:
            raise ValueError("EEV requires an independently validated EV investment.")
        plan = chosen["plan"]
    attempt = path / args.case / args.attempt
    attempt.mkdir(parents=True, exist_ok=False)
    request = seal_record({
        "study_sha256": study["sha256"], "component": args.case,
        "bundle": study["bundle"], "bundle_manifest_sha256": study["bundle_manifest_sha256"],
        "scenario": spec["scenario"], "input_sha256": spec["input_sha256"],
        "engine_sha256": source_identity(), "runner_sha256": runner_identity(),
        "ev_plan": plan, "ev_plan_sha256": canonical_hash(plan) if plan else None,
        "thread_sample_seconds": args.thread_sample_seconds,
        "slurm_job": os.environ["SLURM_JOB_ID"],
    })
    write(attempt / "request.json", request)
    status = capture_attempt(attempt, request, license_file, args.thread_sample_seconds)
    if status == "collected":
        write(attempt / "receipt.json", seal_record({
            "study_sha256": study["sha256"], "component": args.case,
            "input_sha256": spec["input_sha256"], "ev_plan_sha256": request["ev_plan_sha256"],
            "evidence": read(attempt / "worker-result.json"),
            "vector_sha256": file_sha256(attempt / "result.json"),
        }))
    write(attempt / "terminal.json", {"status": status})
    print(json.dumps({"status": status, "attempt": str(attempt)}))
    return int(status != "collected")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    prepare = commands.add_parser("prepare", help="Create a solver-free study manifest")
    prepare.add_argument("--bundle", type=Path, required=True)
    prepare.add_argument("--rp-archive", type=Path)
    prepare.add_argument("--det-archive", type=Path)
    report = commands.add_parser("report", help="Read receipts and report available bounds offline")
    solve = commands.add_parser("solve", help="Run one explicitly selected component")
    solve.add_argument("--case", required=True)
    solve.add_argument("--attempt", required=True)
    solve.add_argument("--license-file", type=Path, required=True)
    solve.add_argument("--thread-sample-seconds", type=float, default=1.0)
    solve.add_argument("--ack", required=True)
    for command in (prepare, report, solve):
        command.add_argument("--study", type=Path, required=True)
    worker = commands.add_parser("_worker")
    worker.add_argument("--attempt-dir", type=Path, required=True)
    args = parser.parse_args(argv)
    if args.command == "_worker":
        solve_worker(args.attempt_dir)
        return 0
    path = args.study.resolve()
    if args.command == "prepare":
        bundle = args.bundle.resolve(strict=True)
        if path.is_relative_to(bundle) or path.exists():
            raise ValueError("Use a new study directory outside the normalized bundle.")
        manifest = study_manifest(bundle, args.rp_archive, args.det_archive)
        path.mkdir(parents=True, exist_ok=False)
        write(path / "study.json", manifest)
        print(json.dumps({"status": "prepared", "study": str(path), "sha256": manifest["sha256"]}))
        return 0
    study = load_study(path)
    if args.command == "solve":
        return run_case(args, path, study)
    print(json.dumps(assemble_report(path, study), indent=2, allow_nan=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
