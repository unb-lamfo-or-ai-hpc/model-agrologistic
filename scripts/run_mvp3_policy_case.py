"""One manually chosen policy case at the accepted K=4 reference; no K sweep."""
from __future__ import annotations

import argparse
import importlib.metadata
import json
import os
import subprocess
import sys
import time
from dataclasses import asdict, fields
from datetime import UTC, datetime
from pathlib import Path

SOURCE = "6426d1b705872d148955839005d95f4aff06b6d6992d1e435fe2e252474afe7b"
BASELINE = {
    "det": "e3466e4c63f1d876a68e550a28f764f7b5c40983c0a33b43d5c165ac070c1c8b",
    "sto": "44f9c67270be5c4446c2355ad61ef89b16e6ec7fbed137f932fff4b0eab151ed",
}
REFERENCE_LEDGER = {
    "det": "9ceb2e40c54efb240734e05e8383c1c559ed1ab02a53a6cbfea008a15e04e234",
    "sto": "7149d237fa1232541641c72095172a3d9b9a84147ce908c391f3a7844225b873",
}
ACK = "MVP3_ONE_POLICY_CASE_K4"
WALL_SECONDS = 43140


def read(path):
    return json.loads(Path(path).read_bytes())


def write(path, value):
    with Path(path).open("x", encoding="utf-8", newline="\n") as f:
        json.dump(value, f, allow_nan=False, indent=2)
        f.write("\n")


def stage_imports(stage):
    sys.path.insert(0, str(Path(stage).resolve()))
    from src.logic.parametric_scenarios import source_identity

    if source_identity() != SOURCE:
        raise ValueError("Use the preserved v2 scientific source.")


def reference(reference_dir, mode):
    """Use the reviewed mode-specific reference; never merge or edit its ledger."""
    from src.logic.mvp3_s1i import _seal_state

    folder = Path(reference_dir)
    summary, ledger, request = (read(folder / name) for name in (
        "summary.json", "ledger.json", "request.json"))
    item = ledger["modes"][mode]
    if (
        ledger != _seal_state(ledger) or ledger["source_sha256"] != SOURCE
        or ledger["sha256"] != REFERENCE_LEDGER[mode]
        or (summary["mode"], summary["profile"], summary["K"]) != (mode, "P0", 4)
        or summary["independent_validation"] != "accepted"
        or summary["satisfactory"] is not True
        or summary["continuation"] != item
        or item["status"] != "satisfied" or item["K_ref"] != 4
        or item["next_K"] is not None
        or request["source_sha256"] != SOURCE
        or summary["corrected_baseline_input_sha256"] != BASELINE[mode]
    ):
        raise ValueError("An accepted, satisfactory P0/K4 reference is required.")
    return {"summary": summary, "ledger_sha256": ledger["sha256"]}


def require_compute():
    if sys.platform != "linux" or not all(os.environ.get(k, "").isdecimal()
                                         for k in ("SLURM_JOB_ID", "SLURM_STEP_ID")):
        raise ValueError("Scientific execution requires a numeric Linux compute step.")
    if sys.version_info[:2] != (3, 13) or importlib.metadata.version("gurobipy") != "14.0.0":
        raise ValueError("Use the existing Python3.13/Gurobi14.0.0 environment.")


def check(args):
    stage_imports(args.stage)
    from src.logic.mvp3_s1i import PROFILES

    if args.profile not in PROFILES or args.profile == "P0":
        raise ValueError("P0 is a consumed reference, not a new policy run.")
    ref = reference(args.reference, args.mode)
    return {"status": "checked_not_executed", "mode": args.mode,
            "profile": args.profile, "K": 4, "source_sha256": SOURCE,
            "reference_ledger_sha256": ref["ledger_sha256"],
            "beta": PROFILES[args.profile][0], "alpha": PROFILES[args.profile][1],
            "optimizer_called": False}


def solve(output):
    started = time.monotonic()
    require_compute()
    request = read(output / "request.json")
    stage_imports(request["stage"])
    from src.logic.effective_baseline import load_bundle
    from src.logic.mvp3_chronology import chronological_baseline, require_calendar_order
    from src.logic.mvp3_s1i import KEY, prepare_case
    from src.logic.native_effective import reference_solver_config
    from src.logic.optimization_gurobipy import solve_model_gurobipy

    ref = reference(request["reference"], request["mode"])
    if ref["ledger_sha256"] != request["reference_ledger_sha256"]:
        raise ValueError("Reference changed after the manual start.")
    data, cfg = load_bundle(Path(request["stage"]) / "inputs/normalized-v2",
                            215, request["mode"])
    baseline, chronology = chronological_baseline(data, cfg)
    if chronology["corrected_input_sha256"] != ref["summary"]["corrected_baseline_input_sha256"]:
        raise ValueError("Reference baseline changed.")
    data = prepare_case(baseline, cfg, K=4, profile=request["profile"])
    require_calendar_order(data)
    solver = reference_solver_config(log_file=str(output / "gurobi.log"))
    write(output / "chronology.json", chronology)
    write(output / "case.json", {"case": data.metadata[KEY],
                                 "model_config": asdict(cfg), "solver_config": asdict(solver)})
    result = solve_model_gurobipy(data, cfg, solver)
    result.metadata["mvp3_chronology"] = chronology
    write(output / "result.json", {f.name: getattr(result, f.name) for f in fields(result)})
    val = result.metadata["effective_validation"]
    summary = {"mode": cfg.mode, "profile": request["profile"], "K": 4,
               "reference_ledger_sha256": ref["ledger_sha256"],
               "status": result.status, "has_solution": result.has_solution,
               "objective": result.objective_value, "common_relative_gap": result.mip_gap,
               "objective_bound": result.metadata.get("objective_bound"),
               "chronology_sha256": chronology["sha256"],
               "corrected_baseline_input_sha256": chronology["corrected_input_sha256"],
               "independent_validation": val["status"],
               "four_penalties_zero": val.get("s1i_zero_penalties", {}).get("satisfactory"),
               "wall_seconds": time.monotonic() - started,
               "reference_ledger_modified": False, "automatic_follow_on": False}
    write(output / "summary.json", summary)
    if result.has_solution and val["status"] != "accepted":
        raise ValueError("Returned policy vector failed independent validation.")


def run(args):
    if args.ack != ACK:
        raise ValueError("One-case acknowledgement required.")
    require_compute()
    checked = check(args)
    output = args.output.resolve()
    stage = args.stage.resolve()
    reference_dir = args.reference.resolve()
    if (output == stage or output.is_relative_to(stage)
            or output == reference_dir or output.is_relative_to(reference_dir)):
        raise ValueError("Use a new output outside the original source/reference.")
    if not args.license_file.is_file():
        raise ValueError("Existing license path required; contents are never read here.")
    output.mkdir(parents=True, exist_ok=False)
    request = {**checked, "stage": str(stage), "reference": str(reference_dir),
               "status": "requested_one_manual_policy_case",
               "started_at_utc": datetime.now(UTC).isoformat(),
               "native_time_limit_seconds": 28800, "wall_limit_seconds": WALL_SECONDS,
               "allocation": {k: os.environ.get(k) for k in (
                   "SLURM_JOB_ID", "SLURM_STEP_ID", "SLURM_JOB_NODELIST", "SLURM_CPUS_PER_TASK")}}
    del request["optimizer_called"]
    write(output / "request.json", request)
    terminal = {"status": "execution_failed", "worker_returncode": None}
    try:
        child = subprocess.run([sys.executable, "-X", "utf8", "-I", "-B",
                                str(Path(__file__).resolve()), "_solve", "--output", str(output)],
                               env={**os.environ,
                                    "GRB_LICENSE_FILE": str(args.license_file.resolve())},
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                               timeout=WALL_SECONDS)
        terminal["worker_returncode"] = child.returncode
        if child.returncode == 0 and (output / "summary.json").is_file():
            terminal.update(status="collected", summary=read(output / "summary.json"))
        elif (output / "worker-failure.json").is_file():
            terminal["worker_failure"] = read(output / "worker-failure.json")
    except Exception as exc:
        terminal["error_class"] = type(exc).__name__
    write(output / "terminal.json", terminal)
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
        p.add_argument("--profile", choices=tuple(f"P{x}" for x in range(1, 9)), required=True)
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
            write(args.output / "worker-failure.json", failure)
            return 1
        return 0
    except Exception as exc:
        print(json.dumps({"status": "refused", "error_class": type(exc).__name__}))
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
