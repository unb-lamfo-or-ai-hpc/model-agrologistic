"""Linux per-thread CPU observations for the optional MVP3 worker."""
from __future__ import annotations

import bisect
import csv
import json
import os
import threading
import time
from pathlib import Path


def proc_snapshot(root_pid, proc=Path("/proc")):
    """Read the worker and visible descendants, with PID/TID start-time identity."""
    pending = [root_pid]
    visited = set()
    rows = []
    errors = 0
    while pending:
        pid = pending.pop()
        if pid in visited:
            continue
        visited.add(pid)
        try:
            tasks = list((proc / str(pid) / "task").iterdir())
        except OSError:
            errors += 1
            continue
        for task in tasks:
            try:
                stat = (task / "stat").read_text().rsplit(")", 1)[1].split()
                row = [pid, int(task.name), int(stat[19]), int(stat[11]), int(stat[12])]
            except (OSError, ValueError, IndexError):
                errors += 1
                continue
            rows.append(row)
            try:
                pending.extend(map(int, (task / "children").read_text().split()))
            except (OSError, ValueError):
                errors += 1
    return sorted(rows), errors


class ThreadTrace:
    """Sample the worker from the supervising process, outside the worker's GIL."""

    def __init__(self, file, pid, interval, max_samples):
        self.file = file
        self.pid = pid
        self.interval = interval
        self.max_samples = max_samples
        self.stop = threading.Event()
        self.thread = threading.Thread(target=self.sample, name="mvp3-thread-observer")
        self.summary = {}

    def sample(self):
        samples = 0
        seconds = 0.0
        error = None
        started_cpu = time.thread_time()
        try:
            with self.file.open("x", encoding="utf-8") as stream:
                while not self.stop.is_set() and samples < self.max_samples:
                    start = time.perf_counter()
                    rows, errors = proc_snapshot(self.pid)
                    stop = time.perf_counter()
                    seconds += stop - start
                    record = {
                        "start": start, "end": stop, "errors": errors, "threads": rows,
                    }
                    stream.write(json.dumps(record, separators=(",", ":")) + "\n")
                    stream.flush()
                    samples += 1
                    self.stop.wait(max(self.interval - (time.perf_counter() - start), 0))
        except OSError as exc:
            error = type(exc).__name__
        finally:
            self.summary = {
                "samples": samples, "interval_seconds": self.interval,
                "inspection_wall_seconds": seconds,
                "sampler_cpu_seconds": time.thread_time() - started_cpu,
                "sample_cap_reached": samples == self.max_samples,
                "observer_error": error, "clock_ticks_per_second": os.sysconf("SC_CLK_TCK"),
            }

    def __enter__(self):
        self.thread.start()
        return self

    def __exit__(self, *_):
        self.stop.set()
        self.thread.join()


def windows(samples, boundaries, hz, interval):
    """Use adjacent snapshots in one phase segment, retaining observed lower bounds."""
    current = next(samples, None)
    for following in samples:
        a, b = current, following
        current = following
        before = bisect.bisect_right(boundaries, a["start"]) - 1
        after = bisect.bisect_right(boundaries, b["end"]) - 1
        if before != after or before < 0 or before >= len(boundaries) - 1:
            continue
        length = (b["start"] + b["end"] - a["start"] - a["end"]) / 2
        if length <= 0:
            continue
        left = {tuple(row[:3]): row[3] + row[4] for row in a["threads"]}
        right = {tuple(row[:3]): row[3] + row[4] for row in b["threads"]}
        common_keys = left.keys() & right.keys()
        deltas = [right[key] - left[key] for key in common_keys]
        yield before, {
            "seconds": length,
            "active": sum(delta > 0 for delta in deltas),
            "cpu_seconds": sum(delta for delta in deltas if delta > 0) / hz,
            "complete": (
                bool(common_keys) and left.keys() == right.keys()
                and not a["errors"] and not b["errors"] and all(delta >= 0 for delta in deltas)
                and length <= interval * 2
                and max(a["end"] - a["start"], b["end"] - b["start"]) <= interval
            ),
        }


def summarize(trace_path, progress_path, origin, observation):
    """Join the two monotonic clocks via the worker's ResourceSession origin."""
    transitions = [(origin, "initialization")]
    ended = False
    with progress_path.open(encoding="utf-8", newline="") as stream:
        for record in csv.DictReader(stream):
            if record["event"] in ("phase_boundary", "execution_end"):
                transitions.append((origin + float(record["elapsed_seconds"]), record["phase"]))
                ended = ended or record["event"] == "execution_end"
    if not ended and observation.get("worker_observed_until", 0) > transitions[-1][0]:
        transitions.append((observation["worker_observed_until"], transitions[-1][1]))
    if len(transitions) < 2 or not trace_path.is_file():
        return {**observation, "status": "unavailable", "phases": {}}
    boundaries = [timestamp for timestamp, _ in transitions]
    phases = {}
    for (start, phase), (end, _) in zip(transitions, transitions[1:], strict=False):
        values = phases.setdefault(phase, {
            "wall_seconds": 0.0, "complete_windows": 0, "incomplete_windows": 0,
            "covered_wall_seconds": 0.0, "sampled_cpu_seconds": 0.0,
            "peak_threads_with_cpu": None, "observed_cpu_seconds_lower_bound": 0.0,
            "peak_threads_with_cpu_lower_bound": 0,
        })
        values["wall_seconds"] += end - start
    with trace_path.open(encoding="utf-8") as stream:
        records = (json.loads(line) for line in stream)
        for index, sample in windows(
            records, boundaries, observation["clock_ticks_per_second"],
            observation["interval_seconds"],
        ):
            values = phases[transitions[index][1]]
            values["observed_cpu_seconds_lower_bound"] += sample["cpu_seconds"]
            values["peak_threads_with_cpu_lower_bound"] = max(
                values["peak_threads_with_cpu_lower_bound"], sample["active"],
            )
            if not sample["complete"]:
                values["incomplete_windows"] += 1
                continue
            values["complete_windows"] += 1
            values["covered_wall_seconds"] += sample["seconds"]
            values["sampled_cpu_seconds"] += sample["cpu_seconds"]
            current_peak = values["peak_threads_with_cpu"] or 0
            values["peak_threads_with_cpu"] = max(current_peak, sample["active"])
    for values in phases.values():
        wall = values["wall_seconds"]
        covered = values["covered_wall_seconds"]
        values["coverage_fraction"] = covered / wall if wall > 0 else None
        values["mean_cpu_equivalents"] = (
            values["sampled_cpu_seconds"] / covered if covered else None
        )
    return {**observation, "status": "observed", "terminal_phase_censored": not ended,
            "phases": phases}
