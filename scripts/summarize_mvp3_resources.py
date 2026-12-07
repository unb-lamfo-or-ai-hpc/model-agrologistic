"""Summarize completed or partial telemetry without importing a solver."""
from __future__ import annotations

import argparse
import csv
import json
import re
from collections import defaultdict
from pathlib import Path

GAPS = (0.10, 0.05, 0.01, 0.0001)
PEAK_FIELDS = ("process_tree_rss_bytes", "cgroup_current_bytes", "root_native_threads")
THREAD_PATTERNS = {
    "header_ceiling": r"using up to (\d+) threads",
    "barrier": r"^\s*Threads\s*:\s*(\d+)\s*$",
    "final": r"^Thread count was (\d+)",
}
TIME_PATTERNS = {
    "presolve": r"^Presolve time: ([\d.]+)s",
    "root_relaxation": r"^Root relaxation: .*?, ([\d.]+) seconds",
    "search_report": r"^Explored .*? in ([\d.]+) seconds",
}


def rows(path):
    if path.is_file():
        with path.open(encoding="utf-8", newline="") as stream:
            return list(csv.DictReader(stream))
    return []


def summarize(output):
    """Keep sampled phase peaks and the native and application milestone clocks separate."""
    directory = output / "resources"
    observations = defaultdict(list)
    for record in rows(directory / "resource_timeseries.csv"):
        if record.get("phase") and record.get("elapsed_seconds"):
            observations[record["phase"]].append(record)
    progress = rows(directory / "solver_progress.csv")
    boundaries = [("initialization", 0.0)]
    milestones = {}
    terminal = None
    native_terminal = None
    for row in progress:
        if not row.get("elapsed_seconds") or not row.get("event"):
            continue
        when = float(row["elapsed_seconds"])
        if row["event"] == "phase_boundary":
            boundaries.append((row["phase"], when))
        if row["event"] == "execution_end":
            terminal = when
        if row["event"] == "native_termination":
            native_terminal = row
        if row.get("gap_threshold"):
            milestones.setdefault(float(row["gap_threshold"]), row)
    phases = []
    for index, (name, start) in enumerate(boundaries):
        # A partial worker can leave the final phase without an end event or any samples.
        end = boundaries[index + 1][1] if index + 1 < len(boundaries) else terminal
        samples = observations[name]
        peaks = {}
        for key in PEAK_FIELDS:
            values = [int(sample[key]) for sample in samples if sample.get(key)]
            peaks[key] = {"sampled_max": max(values, default=None), "samples": len(values)}
        phases.append({
            "phase": name, "elapsed_seconds": end - start if end is not None else None,
            "last_sample_seconds": max((float(s["elapsed_seconds"]) for s in samples),
                                       default=None),
            "samples": len(samples), **peaks,
        })
    log_file = output / "gurobi.log"
    log = log_file.read_text(encoding="utf-8", errors="replace") if log_file.is_file() else ""
    summary_path = output / "summary.json"
    validation = None
    if summary_path.is_file():
        try:
            validation = json.loads(summary_path.read_text(encoding="utf-8")).get(
                "independent_validation"
            )
        except (ValueError, OSError):
            pass  # A kill during export can leave an incomplete terminal summary.
    return {
        "schema": "mvp3-resource-summary-v1",
        "worker_telemetry_closed": (directory / "manifest.json").is_file(),
        "terminal_vector_validation": validation,
        "native_termination": native_terminal,
        "phases": phases,
        "gurobi_log_threads": {name: [int(n) for n in re.findall(pattern, log, re.M)]
                               for name, pattern in THREAD_PATTERNS.items()},
        "gurobi_log_reported_seconds": {
            name: [float(n) for n in re.findall(pattern, log, re.M)]
            for name, pattern in TIME_PATTERNS.items()
        },
        "thresholds": [
            {"gap": threshold, "status": milestones[threshold]["event"],
             "native_seconds": (float(raw) if (raw := milestones[threshold]["native_seconds"])
                                else None),
             "application_seconds": float(milestones[threshold]["elapsed_seconds"])}
            if threshold in milestones else
            {"gap": threshold, "status": "unobserved_censored",
             "native_seconds": None, "application_seconds": None}
            for threshold in GAPS
        ],
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    print(json.dumps(summarize(parser.parse_args().output), indent=2, allow_nan=False))
