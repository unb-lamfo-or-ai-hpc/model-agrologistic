"""Recover observed timings and resources from accepted reviews and frozen archives."""

import argparse
import csv
import hashlib
import json
import re
import tarfile
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / "docs/evidence"
THRESHOLDS = (("Q10", 10.0), ("Q05", 5.0), ("Q01", 1.0), ("Q001", 0.01))
PROGRESS = re.compile(
    r"^[ \t]*(?:[H*][ \t]*)?\d+[ \t]+\d+[ \t]+[^\n]*?([\d.]+)%[ \t]+"
    r"\S+[ \t]+(\d+)s[ \t]*\r?$",
    re.MULTILINE,
)


def read(path):
    return json.loads(path.read_bytes())


def first_match(pattern, log, converter=int):
    hit = re.search(pattern, log, re.MULTILINE)
    return converter(hit[1]) if hit else None


def phase_delta(events, a, b):
    return (events[b] - events[a]).total_seconds() if a in events and b in events else None


def log_members(path, expected):
    with path.open("rb") as file:
        if hashlib.file_digest(file, "sha256").hexdigest() != expected:
            raise ValueError(f"Archive digest mismatch: {path.name}")
        file.seek(0)
        log, event_rows, metadata, accounting = None, None, {}, None
        with tarfile.open(fileobj=file, mode="r:gz") as archive:
            for member in archive:
                if Path(member.name).name.startswith("accounting-") and member.size < 65536:
                    accounting = archive.extractfile(member).read().decode("utf-8").splitlines()
                if member.name.endswith("/result.json"):
                    result = archive.extractfile(member)
                    if member.size > 4 * 1024**2:
                        result.seek(member.size - 4 * 1024**2)
                    tail = result.read()
                    marker = b'\n  "metadata": '
                    if marker in tail:
                        metadata = json.JSONDecoder().raw_decode(
                            tail.rsplit(marker, 1)[1].decode("utf-8")
                        )[0]
                    break
                if member.name.endswith(("/gurobi.log", "/events.jsonl")):
                    if not member.isfile() or member.size > 8 * 1024**2:
                        raise ValueError(f"Invalid log member: {member.name}")
                    data = archive.extractfile(member).read().decode("utf-8")
                    if member.name.endswith("/gurobi.log"):
                        log = data
                    else:
                        event_rows = [json.loads(line) for line in data.splitlines()]
    if log is None:
        raise ValueError(f"No native log in {path.name}")
    events = {row["phase"]: datetime.fromisoformat(row["at_utc"]) for row in event_rows or []}
    return log, events, metadata, accounting


def recorded_resources(report):
    resources = report.get("resources", {})
    scheduler = report.get("scheduler", {})
    native = report.get("native_observations", {})
    timing = report.get("timings") or resources.get("timings") or {}
    records = resources.get("scheduler_records") or []
    if records and all(isinstance(row, list) for row in records):
        job, _, _, elapsed, cpus, mem, _, node = records[0]
        assert str(job).isdigit()
        wall = sum(int(x) * 60**j for j, x in enumerate(reversed(elapsed.split(":"))))
    else:
        wall = resources.get("scheduler_elapsed_seconds") or scheduler.get("elapsed_seconds")
        cpus = resources.get("root_cpus") or scheduler.get("root_cpus")
        mem = resources.get("memory_requested") or scheduler.get("requested_memory")
        node = resources.get("node") or scheduler.get("node")
    rss = (
        resources.get("step_MaxRSS_KiB")
        or scheduler.get("step_MaxRSS_K")
        or scheduler.get("step_maxrss_KiB")
    )
    solver_mem = resources.get("solver_peak_memory_decimal_GB") or native.get(
        "solver_peak_memory_decimal_gb"
    )
    return timing, wall, cpus, mem, node, rss, solver_mem


def recover(row, path, archive_root, accepted=True):
    report = read(path)
    identity = report["archive"]
    filename = identity.get("filename") or Path(identity.get("local_path") or identity["path"]).name
    expected = identity.get("actual_sha256") or identity["sha256"]
    log, events, metadata, accounting = log_members(archive_root / filename, expected)
    timing, wall, cpus, mem, node, rss, solver_mem = recorded_resources(report)
    timing = metadata.get("timings", timing)
    solver_mem = metadata.get("solver_peak_memory_decimal_gb", solver_mem)
    if accounting and len(accounting[0].split("|")) >= 8:
        mem = mem or accounting[0].split("|")[5]
    summary = report.get("summary", {})
    gap = summary.get("common_relative_gap")
    native_runtime = timing.get("solver_reported_runtime_seconds")
    if accepted and native_runtime is None:
        native_runtime = first_match(r"^Explored .* in ([\d.]+) seconds", log, float)
    final_runtime = native_runtime if accepted else None
    quality = {}
    for name, threshold in THRESHOLDS:
        # Rounded progress rows provide an observation, not an exact crossing time.
        # Use half a display unit to guard thresholds on the rounding boundary.
        for hit in PROGRESS.finditer(log):
            displayed, seconds = hit.groups()
            half = 0.5 * 10 ** -len(displayed.partition(".")[2])
            if float(displayed) + half <= threshold:
                quality[name] = (int(seconds), "rounded_log")
                break
        else:
            if accepted and gap is not None and gap * 100 <= threshold:
                quality[name] = (native_runtime, "terminal_certificate")
            else:
                quality[name] = (None, "not_certified_in_retained_records")
    dims = re.search(r"Optimize a model with (\d+) rows, (\d+) columns and (\d+) nonzeros", log)
    result = {
        "case": row["case"],
        "job": int(re.search(r"_(\d{7})_", path.name)[1]),
        "accepted_vector": accepted,
        "native_status": summary.get("status") if accepted else "OOM",
        "source_review": path.name,
        "archive_sha256": expected,
        "log_sha256": hashlib.sha256(log.encode("utf-8")).hexdigest(),
        "matrix_rows": int(dims[1]) if dims else None,
        "matrix_columns": int(dims[2]) if dims else None,
        "matrix_nonzeros": int(dims[3]) if dims else None,
        "slurm_node": node,
        "slurm_allocation_cpus": cpus,
        "slurm_requested_memory": mem,
        "slurm_elapsed_s": wall,
        "slurm_step_MaxRSS_GiB": rss / 1024**2 if rss is not None else None,
        "gurobi_peak_memory_decimal_GB": solver_mem,
        "gurobi_threads_up_to": first_match(r"using up to (\d+) threads", log),
        "gurobi_threads_final": first_match(r"^Thread count was (\d+)", log),
        "gurobi_barrier_threads": first_match(r"^[ \t]+Threads[ \t]*:[ \t]*(\d+)", log),
        "input_load_s": phase_delta(events, "load_inputs", "derive_case"),
        "pre_native_s_includes_build": phase_delta(events, "load_inputs", "native_ready"),
        "model_build_s": timing.get("model_build_seconds"),
        "presolve_reported_s": first_match(r"^Presolve time: ([\d.]+)s", log, float),
        "root_reported_s": first_match(r"^Root relaxation: .*?, ([\d.]+) seconds", log, float),
        "optimization_wall_s": timing.get("optimization_seconds"),
        "optimization_native_s": final_runtime,
        "first_incumbent_application_optimization_s": metadata.get(
            "time_to_first_incumbent_seconds"
        ),
        "last_progress_log_s": max((int(x[2]) for x in PROGRESS.finditer(log)), default=None),
        "result_extraction_s": timing.get("result_extraction_seconds"),
        "post_native_to_collected_s_includes_extraction": phase_delta(
            events, "export_validation", "collected"
        ),
        "validation_only_s": None,
        "export_only_s": None,
        "worker_elapsed_s": summary.get("wall_seconds"),
        "terminal_gap_pct": 100 * gap if gap is not None else None,
        "phase_RSS_available": False,
    }
    for name, (seconds, source) in quality.items():
        result[f"{name}_observed_s"] = seconds
        result[f"{name}_basis"] = source
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archives", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    rows = read(EVIDENCE / "mvp3_observed_frontier_20261203.json")["rows"]
    results = []
    for row in rows:
        if row["profile"] in ("P1", "P2"):
            paths = list(
                EVIDENCE.glob(f"mvp3_beta_{row['profile']}_{row['mode']}_K1_*_review_20261203.json")
            )
            (path,) = paths
        else:
            path = EVIDENCE / row["source_review"]
        result = recover(
            {"case": row["case"]},
            path,
            args.archives,
        )
        results.append(result)
    oom = EVIDENCE / "mvp3_sto_k2_v2_2305552_oom_review_20261201.json"
    results.append(recover({"case": "sto/P0/K2 (OOM)", "job": 2305552}, oom, args.archives, False))
    assert len(results) == 17 and len({row["job"] for row in results}) == 17
    args.output.mkdir(parents=True, exist_ok=True)
    with (args.output / "h215_run_resources.csv").open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=results[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(results)
    (args.output / "h215_run_resources.json").write_text(
        json.dumps(results, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n"
    )
    print(f"{len(results)} verified archives")


if __name__ == "__main__":
    main()
