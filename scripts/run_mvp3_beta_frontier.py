"""One human-invoked beta/K case; P0 reference ledgers remain closed and unchanged."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
import sys
import time
from dataclasses import asdict, fields
from datetime import UTC, datetime
from math import fsum
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import run_mvp3_policy_case as base  # noqa: E402

ACK = "MVP3_ONE_BETA_FRONTIER_CASE"
BETAS = {"P1": .9, "P2": .95}
PURPOSE = "beta_service_frontier_with_emergencies_allowed"


def admit(K, profile, previous, *, initial_four=False):
    """Sequential K by target; a P0 shortfall or a censored run excludes no K."""
    if type(K) is not int or K not in (1, 2) or profile not in BETAS:
        raise ValueError("Only P1/P2 at K1/K2; reuse the known K3 witness if needed.")
    if initial_four:
        if K != 1 or previous is not None:
            raise ValueError("The authorized four-case window is independent K1 only.")
        return []
    if previous is None:
        if (K, profile) != (1, "P1"):
            raise ValueError("Start with beta90/K1 in each mode.")
        return []
    old_K, old_profile = previous["K"], previous["profile"]
    excluded = previous["proven_lower_K_infeasible"]
    if excluded != list(range(1, old_K)):
        raise ValueError("Incomplete lower-K evidence.")
    if previous["decision"] == "native_infeasible":
        if profile != old_profile or K != old_K + 1:
            raise ValueError("Advance one K for the same beta after native infeasibility only.")
        return excluded + [old_K]
    if previous["decision"] == "target_met":
        if previous["beta_095_met"]:
            raise ValueError("Both beta floors already witnessed: stop and reuse this vector.")
        if old_profile == "P1" and profile == "P2" and K == old_K:
            return excluded
        raise ValueError("The beta target has been met: do not advance K.")
    raise ValueError("Unresolved/censored/invalid run: no higher K or new beta admitted.")


def previous_result(path, mode):
    if path is None:
        return None, None
    folder = Path(path).resolve()
    request = base.read(folder / "request.json")
    summary = base.read(folder / "summary.json")
    terminal = base.read(folder / "terminal.json")
    if (request.get("purpose") != PURPOSE or request["mode"] != mode
            or request["source_sha256"] != base.SOURCE
            or terminal["status"] != "collected" or terminal["worker_returncode"] != 0
            or terminal["summary"] != summary
            or summary["mode"] != mode or summary["purpose"] != PURPOSE
            or summary["source_sha256"] != base.SOURCE
            or summary["corrected_baseline_input_sha256"] != base.BASELINE[mode]
            or (request["K"], request["profile"]) != (summary["K"], summary["profile"])
            or summary["proven_lower_K_infeasible"] != request["proven_lower_K_infeasible"]):
        raise ValueError("Previous result identity differs or has no conclusive collection.")
    if summary["decision"] == "native_infeasible" and not (
        summary["status"] == "infeasible" and summary["gurobi_status_code"] == 3
        and summary["has_solution"] is False
    ):
        raise ValueError("Infeasibility must be the unambiguous native return.")
    if summary["decision"] == "target_met" and not (
        summary["has_solution"] and summary["independent_validation"] == "accepted"
        and summary["target_beta_met"]
    ):
        raise ValueError("Target requires an accepted original vector and policy rows.")
    digest = hashlib.sha256((folder / "summary.json").read_bytes()).hexdigest()
    return summary, digest


def check(args):
    base.stage_imports(args.stage)
    ref = base.reference(args.reference, args.mode)
    previous, digest = previous_result(args.previous, args.mode)
    initial_four = bool(getattr(args, "initial_four", False))
    excluded = admit(args.K, args.profile, previous, initial_four=initial_four)
    return {"status": "checked_not_executed", "purpose": PURPOSE, "mode": args.mode,
            "profile": args.profile, "K": args.K, "beta": BETAS[args.profile], "alpha": None,
            "source_sha256": base.SOURCE, "reference_ledger_sha256": ref["ledger_sha256"],
            "previous_summary_sha256": digest, "proven_lower_K_infeasible": excluded,
            "initial_four": initial_four,
            "optimizer_called": False}


def beta_rows(data, cfg, result):
    """Additional horizon accounting for both floors, after original validation."""
    scenarios = data.scenarios if cfg.mode == "sto" else ["deterministic"]
    rows = []
    for scenario in scenarios:
        vector_s = scenario if cfg.mode == "sto" else None
        for product in data.products:
            demand = fsum(
                data.demand_dom_s[scenario, c, product, t] if cfg.mode == "sto"
                else data.demand_dom[c, product, t]
                for c in data.domestic_customers for t in data.periods)
            unmet = fsum(r["value"] for r in result.unmet_demand
                         if r.get("scenario") == vector_s and r["product"] == product
                         and r["customer"] in data.domestic_customers)
            row = {"scenario": scenario, "product": product, "demand_t": demand,
                   "unmet_t": unmet, "service_fraction": 1 - unmet / demand if demand else None}
            for label, beta in (("090", .9), ("095", .95)):
                rhs = (1 - beta) * demand
                tolerance = 1e-5 + 1e-8 * max(abs(unmet), abs(rhs))
                row["beta_" + label + "_met"] = unmet <= rhs + tolerance
                row["beta_" + label + "_rhs_t"] = rhs
                row["beta_" + label + "_tolerance_t"] = tolerance
            rows.append(row)
    return rows


def classify(result, rows, profile):
    val = result.metadata["effective_validation"]
    policy = val.get("effective_policy_validation", {})
    label = "090" if profile == "P1" else "095"
    if (result.has_solution and val["status"] == "accepted"
            and policy.get("status") == "accepted" and rows
            and len(policy["rows"]) == len(rows)
            and all(x["control"] == "beta" and x["status"] == "accepted"
                    and x["fraction"] == BETAS[profile] for x in policy["rows"])
            and all(x["beta_" + label + "_met"] for x in rows)):
        return "target_met"
    if (not result.has_solution and result.status == "infeasible"
            and result.metadata.get("gurobi_status_code") == 3):
        return "native_infeasible"
    return "hold_unresolved"


def solve(output):
    base.require_compute()
    request = base.read(output / "request.json")
    base.stage_imports(request["stage"])
    from src.logic.effective_baseline import load_bundle
    from src.logic.mvp3_chronology import chronological_baseline, require_calendar_order
    from src.logic.mvp3_s1i import KEY, prepare_case
    from src.logic.native_effective import reference_solver_config
    from src.logic.optimization_gurobipy import solve_model_gurobipy

    previous, digest = previous_result(request["previous"], request["mode"])
    if (digest != request["previous_summary_sha256"] or
            admit(request["K"], request["profile"], previous,
                  initial_four=request.get("initial_four", False))
            != request["proven_lower_K_infeasible"]):
        raise ValueError("Predecessor changed after manual admission.")
    ref = base.reference(request["reference"], request["mode"])
    if ref["ledger_sha256"] != request["reference_ledger_sha256"]:
        raise ValueError("Reference changed.")
    baseline, cfg = load_bundle(Path(request["stage"]) / "inputs/normalized-v2",
                                215, request["mode"])
    baseline, chronology = chronological_baseline(baseline, cfg)
    if chronology["corrected_input_sha256"] != base.BASELINE[cfg.mode]:
        raise ValueError("Chronological baseline changed.")
    data = prepare_case(baseline, cfg, K=request["K"], profile=request["profile"])
    require_calendar_order(data)
    solver = reference_solver_config(log_file=str(output / "gurobi.log"))
    base.write(output / "chronology.json", chronology)
    base.write(output / "case.json", {"case": data.metadata[KEY],
                                      "model_config": asdict(cfg), "solver_config": asdict(solver)})
    started = time.monotonic()
    result = solve_model_gurobipy(data, cfg, solver)
    result.metadata["mvp3_chronology"] = chronology
    val = result.metadata["effective_validation"]
    rows = beta_rows(data, cfg, result) if (
        result.has_solution and val["status"] == "accepted") else []
    decision = classify(result, rows, request["profile"])
    beta95_met = bool(rows) and all(x["beta_095_met"] for x in rows)
    summary = {k: request[k] for k in ("purpose", "mode", "profile", "K", "beta", "alpha",
                                      "source_sha256", "proven_lower_K_infeasible")}
    summary.update(status=result.status, has_solution=result.has_solution,
        gurobi_status_code=result.metadata.get("gurobi_status_code"),
        objective=result.objective_value, objective_bound=result.metadata.get("objective_bound"),
        common_relative_gap=result.mip_gap, independent_validation=val["status"],
        chronology_sha256=chronology["sha256"],
        corrected_baseline_input_sha256=chronology["corrected_input_sha256"],
        decision=decision, target_beta_met=decision == "target_met", beta_095_met=beta95_met,
        minimum_K_proven_for_target=decision == "target_met",
        beta_rows=rows, wall_seconds=time.monotonic() - started,
        four_penalties_zero=val.get("s1i_zero_penalties", {}).get("satisfactory"),
        original_reference_Kref=4, original_ledger_modified=False, automatic_follow_on=False,
        next_action=("stop_this_beta; reuse_for_beta95" if beta95_met else
                     "stop_this_beta; investigate_beta95_at_same_K") if decision == "target_met"
        else (("next_K_requires_manual_command" if request["K"] == 1 else
               "reuse_existing_P0_K3_witness_no_native_K3") if decision == "native_infeasible"
              else "hold; no higher_K_or_infeasibility_inference"))
    base.write(output / "result.json", {f.name: getattr(result, f.name) for f in fields(result)})
    base.write(output / "summary.json", summary)
    if result.has_solution and val["status"] != "accepted":
        raise ValueError("Returned vector failed independent validation.")


def run(args):
    if args.ack != ACK:
        raise ValueError("One beta-frontier case acknowledgement required.")
    base.require_compute()
    checked = check(args)
    output, stage, reference = (p.resolve() for p in (args.output, args.stage, args.reference))
    originals = [stage, reference] + ([args.previous.resolve()] if args.previous else [])
    if any(output == p or output.is_relative_to(p) for p in originals):
        raise ValueError("Use a fresh output outside original source and results.")
    if not args.license_file.is_file():
        raise ValueError("Existing child-only license path required.")
    output.mkdir(parents=True, exist_ok=False)
    request = {**checked, "status": "requested_one_manual_beta_case", "stage": str(stage),
               "reference": str(reference),
               "previous": str(args.previous.resolve()) if args.previous else None,
               "started_at_utc": datetime.now(UTC).isoformat(),
               "native_time_limit_seconds": 28800, "wall_limit_seconds": base.WALL_SECONDS,
               "allocation": {k: os.environ.get(k) for k in (
                   "SLURM_JOB_ID", "SLURM_STEP_ID", "SLURM_JOB_NODELIST", "SLURM_CPUS_PER_TASK")}}
    del request["optimizer_called"]
    base.write(output / "request.json", request)
    terminal = {"status": "execution_failed", "worker_returncode": None}
    try:
        child = subprocess.run([sys.executable, "-X", "utf8", "-I", "-B", str(Path(__file__)),
                                "_solve", "--output", str(output)],
                               env={**os.environ,
                                    "GRB_LICENSE_FILE": str(args.license_file.resolve())},
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                               timeout=base.WALL_SECONDS)
        terminal["worker_returncode"] = child.returncode
        if child.returncode == 0 and (output / "summary.json").is_file():
            terminal.update(status="collected", summary=base.read(output / "summary.json"))
        elif (output / "worker-failure.json").is_file():
            terminal["worker_failure"] = base.read(output / "worker-failure.json")
    except Exception as exc:
        terminal["error_class"] = type(exc).__name__
    base.write(output / "terminal.json", terminal)
    print(json.dumps(terminal, allow_nan=False))
    return 0 if terminal["status"] == "collected" else 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    for action in ("check", "run"):
        p = commands.add_parser(action)
        p.add_argument("--stage", type=Path, required=True)
        p.add_argument("--reference", type=Path, required=True)
        p.add_argument("--mode", choices=("det", "sto"), required=True)
        p.add_argument("--profile", choices=("P1", "P2"), required=True)
        p.add_argument("--K", type=int, choices=(1, 2), required=True)
        p.add_argument("--previous", type=Path)
        p.add_argument("--initial-four", action="store_true",
                       help="Explicitly authorized independent P1/P2 at K1; no automatic reuse.")
        if action == "run":
            p.add_argument("--output", type=Path, required=True)
            p.add_argument("--license-file", type=Path, required=True)
            p.add_argument("--ack", required=True)
    p = commands.add_parser("_solve", help=argparse.SUPPRESS)
    p.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    try:
        if args.action == "check":
            print(json.dumps(check(args), allow_nan=False))
            return 0
        if args.action == "run":
            return run(args)
        try:
            solve(args.output.resolve())
        except Exception as exc:
            failure = {"error_class": type(exc).__name__}
            code = getattr(exc, "errno", None)
            if type(exc).__module__.startswith("gurobipy") and type(code) is int:
                failure["native_error_code"] = code
            base.write(args.output / "worker-failure.json", failure)
            return 1
        return 0
    except Exception as exc:
        print(json.dumps({"status": "refused", "error_class": type(exc).__name__}))
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
