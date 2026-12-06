"""Run one manually submitted chronological STO/P0/K4 scale case in a compute step."""

import argparse
import json
import os
import subprocess
import sys
from dataclasses import asdict, fields
from pathlib import Path
from time import perf_counter

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from scripts.qualify_mvp3_h300 import BASELINES, prepare_scale_case  # noqa: E402
from scripts.run_mvp3_single_case import read, require_compute, write  # noqa: E402

ACK = "MVP3_STO_P0_K4_ONE_SCALE_CASE"
WALL_SECONDS = 43140
CPUS = 32


def physical_cpu_subset(allowed, requested, topology=Path("/sys/devices/system/cpu")):
    """Choose one allowed logical CPU from each physical core."""
    selected = {}
    for cpu in sorted(allowed):
        info = topology / f"cpu{cpu}/topology/thread_siblings_list"
        try:
            core = info.read_text(encoding="ascii").strip()
        except OSError:
            core = ""
        if not core:
            if len(allowed) == requested:
                return sorted(allowed)
            raise ValueError("Cannot identify physical cores in the step affinity.") from None
        selected.setdefault(core, cpu)
        if len(selected) == requested:
            return list(selected.values())
    raise ValueError(f"Step exposes {len(selected)} physical cores; {requested} required.")


def cgroup_watermark(location):
    """Read the kernel counters at the discovered memory cgroup, where supported."""
    filenames = {
        1: ("memory.max_usage_in_bytes", "memory.failcnt"),
        2: ("memory.peak", "memory.events"),
    }
    observations = {}
    if location.get("path"):
        for name in filenames.get(location.get("version"), ()):
            try:
                observations[name] = (Path(location["path"]) / name).read_text().strip()
            except OSError:
                observations[name] = None
    return {"version": location.get("version"), "counters": observations}


def solve(output):
    require_compute()
    from src.logic.model_config import SolverConfig
    from src.logic.mvp3_s1i import KEY
    from src.logic.native_effective import reference_solver_config
    from src.logic.optimization_gurobipy import solve_model_gurobipy
    from src.logic.parametric_scenarios import source_identity
    from src.logic.resource_telemetry import CURRENT, ResourceSession, cgroup_memory, phase

    request = read(output / "request.json")
    if (
        request["population"] not in BASELINES
        or (request["mode"], request["profile"], request["K"]) != ("sto", "P0", 4)
        or request["source_sha256"] != source_identity()
    ):
        raise ValueError("Wrong scale case or source.")
    started = perf_counter()
    location = cgroup_memory()
    initial = cgroup_watermark(location)
    session = ResourceSession(
        output / "resources", SolverConfig(resource_max_samples=20000), native_quality=True,
    )
    token = CURRENT.set(session)
    failure = None
    try:
        data, cfg, chronology = prepare_scale_case(request["bundle"], request["population"], phase)
        case = data.metadata[KEY]
        if case["effective_input_sha256"] != request["effective_input_sha256"]:
            raise ValueError("Derived case differs from the qualified mathematical input.")
        solver = reference_solver_config(log_file=str(output / "gurobi.log"))
        write(output / "chronology.json", chronology)
        write(output / "case.json", {
            "case": case, "model_config": asdict(cfg), "solver_config": asdict(solver),
        })
        phase("native_setup")
        result = solve_model_gurobipy(data, cfg, solver)
        result.metadata["mvp3_chronology"] = chronology
        phase("write_outputs")
        write(output / "result.json", {
            key.name: getattr(result, key.name) for key in fields(result)
        })
        validation = result.metadata["effective_validation"]
        write(output / "summary.json", {
            "population": request["population"], "mode": "sto", "profile": "P0", "K": 4,
            "comparison": "fixed_reference_K_from_h215",
            "status": result.status, "has_solution": result.has_solution,
            "objective": result.objective_value, "common_relative_gap": result.mip_gap,
            "objective_bound": result.metadata.get("objective_bound"),
            "independent_validation": validation["status"],
            "satisfactory": validation.get("s1i_zero_penalties", {}).get("satisfactory"),
            "effective_input_sha256": case["effective_input_sha256"],
            "elapsed_seconds": perf_counter() - started,
        })
        phase("outputs_written")
    except Exception as error:
        failure = type(error).__name__
        raise
    finally:
        try:
            session.finish("completed" if failure is None else "failed", exception=failure)
            write(output / "cgroup_watermark.json", {
                "scope": "same_memory_cgroup_as_worker",
                "effective_limit_bytes": location.get("limit_bytes"),
                "before": initial, "after": cgroup_watermark(location),
            })
        finally:
            CURRENT.reset(token)


def run(args):
    from src.logic.parametric_scenarios import source_identity

    if args.ack != ACK:
        raise ValueError("Wrong manual execution acknowledgement.")
    require_compute()
    bundle, output, license_path = map(Path.resolve, (args.bundle, args.output, args.license_file))
    if not (bundle / "manifest.json").is_file() or not license_path.is_file():
        raise ValueError("The normalized input bundle and license path must exist.")
    if output.is_relative_to(bundle):
        raise ValueError("Keep results outside the original input bundle.")
    qualification = read(args.qualification)[str(args.population)]
    source = source_identity()
    if qualification["source_sha256"] != source:
        raise ValueError("Package source differs from the prepared qualification.")
    inherited = sorted(os.sched_getaffinity(0))
    selected = physical_cpu_subset(inherited, args.cpus)
    if selected != inherited:
        os.sched_setaffinity(0, selected)
    if sorted(os.sched_getaffinity(0)) != selected:
        raise ValueError("Cannot enforce the requested CPU affinity within the Slurm step.")
    print(f"MVP3_STEP_AFFINITY inherited={inherited} selected={selected}", flush=True)
    output.mkdir()
    write(output / "request.json", {
        "bundle": str(bundle), "population": args.population,
        "mode": "sto", "profile": "P0", "K": 4, "source_sha256": source,
        "effective_input_sha256": qualification["effective_input_sha256"],
        "allocation": {key: os.environ.get(key) for key in (
            "SLURM_JOB_ID", "SLURM_STEP_ID", "SLURM_CPUS_PER_TASK", "SLURM_JOB_PARTITION",
            "SLURM_JOB_NODELIST", "SLURM_MEM_PER_NODE",
        )},
        "cpu_affinity_inherited": inherited,
        "cpu_affinity": selected,
    })
    outcome = {"status": "execution_failed"}
    try:
        child = subprocess.run(
            [sys.executable, "-X", "utf8", "-I", "-B", __file__, "_solve", "--output", str(output)],
            env={**os.environ, "GRB_LICENSE_FILE": str(license_path)},
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=WALL_SECONDS, check=False,
        )
        outcome["worker_returncode"] = child.returncode
        if child.returncode == 0:
            outcome.update(status="collected", summary=read(output / "summary.json"))
    except subprocess.TimeoutExpired:
        outcome["status"] = "worker_wall_timeout"
    except (OSError, ValueError) as error:
        outcome["error_class"] = type(error).__name__
    write(output / "terminal.json", outcome)
    print(json.dumps(outcome))
    return 0 if outcome["status"] == "collected" else 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_subparsers(dest="action", required=True)
    command = actions.add_parser("run")
    command.add_argument("--population", type=int, choices=BASELINES, required=True)
    command.add_argument("--cpus", type=int, choices=(CPUS,), required=True)
    for key in ("bundle", "output", "license-file", "qualification"):
        command.add_argument("--" + key, type=Path, required=True)
    command.add_argument("--ack", required=True)
    worker = actions.add_parser("_solve")
    worker.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.action == "run":
        return run(args)
    try:
        solve(args.output)
    except Exception as error:
        failure = {"error_class": type(error).__name__}
        code = getattr(error, "errno", None)
        if type(error).__module__.startswith("gurobipy") and type(code) is int:
            failure["native_error_code"] = code
        write(args.output / "worker-failure.json", failure)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
