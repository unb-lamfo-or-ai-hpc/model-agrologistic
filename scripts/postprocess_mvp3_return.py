"""Verify a terminal MVP3 archive and analyze its Gurobi log offline."""

import argparse
import hashlib
import json
import re
import sys
import tarfile
from importlib.abc import MetaPathFinder
from importlib.metadata import version
from pathlib import Path, PurePosixPath
from tempfile import TemporaryDirectory

LOGTOOLS_VERSION = "4.0.1"
CASE_FILES = {
    "gurobi.log", "request.json", "summary.json", "terminal.json", "replication.json",
    "cgroup_watermark.json",
}
FIELDS = {
    "summary": (
        "Version", "Status", "Runtime", "Work", "Threads", "NumConstrs", "NumVars", "NumNZs",
        "PresolvedNumConstrs", "PresolvedNumVars", "PresolvedNumNZs", "Fingerprint",
        "PresolveTime", "RelaxTime", "OrderingTime", "BarIterCount", "NodeCount",
        "SolCount", "ObjVal", "ObjBound", "MIPGap",
    ),
    "rootlp": (
        "Time", "Type", "Iteration", "PObj", "DObj", "PRes", "DRes", "Compl",
        "Objective", "PInf", "DInf",
    ),
    "nodelog": (
        "Time", "CurrentNode", "RemainingNodes", "NewSolution", "Obj", "Depth",
        "IntInf", "Incumbent", "BestBd", "Gap", "ItPerNode",
    ),
}
THREADS = {
    "header_ceiling": r"using up to (\d+) threads",
    "barrier": r"^[ \t]+Threads[ \t]*:[ \t]*(\d+)",
    "final": r"^Thread count was (\d+)",
}
MIP_FOOTER = re.compile(r"^Explored \d+ nodes .*? in ([\d.]+) seconds", re.M)


class RejectNativeImports(MetaPathFinder):
    def find_spec(self, fullname, path=None, target=None):
        if fullname.split(".")[0] in {"gurobipy", "pyscipopt"}:
            raise RuntimeError(f"Offline analysis attempted a native import: {fullname}")
        return None


def read_archive(path, expected, case_name):
    files = {}
    with path.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != expected.lower():
            raise ValueError("Archive SHA-256 differs.")
        stream.seek(0)
        with tarfile.open(fileobj=stream, mode="r:gz") as archive:
            for member in archive:
                if not member.isfile():
                    continue
                name = PurePosixPath(member.name)
                key = None
                if name.parent == PurePosixPath(case_name) and name.name in CASE_FILES:
                    key = name.name
                elif name.name == "accounting.txt" or (
                    len(name.parts) == 1 and name.name.startswith("accounting-")
                    and name.suffix == ".txt"
                ):
                    key = "accounting.txt"
                elif name.name == "resource-summary.json":
                    key = name.name
                if key is not None:
                    if key in files:
                        raise ValueError(f"Duplicate archive evidence: {key}")
                    files[key] = archive.extractfile(member).read()
    return files


def accounting_for(payload, job):
    fields = ("id", "state", "exit_code", "elapsed", "allocated_cpus", "requested_memory",
              "max_rss", "node", "total_cpu", "user_cpu", "system_cpu")
    rows = []
    for line in payload.decode("utf-8").splitlines():
        values = [field.strip() for field in line.split("|")]
        if len(values) >= 3 and (values[0] == job or values[0].startswith(job + ".")):
            rows.append(dict(zip(fields, values, strict=False)))
    root = {(row["state"], row["exit_code"]) for row in rows if row["id"] == job}
    (state, exit_code) = next(iter(root)) if len(root) == 1 else (None, None)
    oom = any(row["state"].startswith("OUT_OF_ME") for row in rows)
    return {"root_state": state, "root_exit_code": exit_code, "oom_observed": oom, "rows": rows}


def analyze_log(payload, output):
    """Extract preserved log observations, with versioned fields and printed thread counts."""
    import gurobi_logtools

    if version("gurobi-logtools") != LOGTOOLS_VERSION:
        raise ValueError(f"Use the validated gurobi-logtools version {LOGTOOLS_VERSION}.")
    text = payload.decode("utf-8", errors="replace")
    with TemporaryDirectory(dir=output) as temporary:
        path = Path(temporary) / "gurobi.log"
        path.write_bytes(payload)
        try:
            result = gurobi_logtools.parse(str(path))
            summary = result.summary().reindex(columns=FIELDS["summary"])
            rootlp = result.progress("rootlp").reindex(columns=FIELDS["rootlp"])
            nodes = result.progress("nodelog").reindex(columns=FIELDS["nodelog"])
        except (IndexError, KeyError, TypeError, ValueError) as error:
            return {
                "status": "unparsed_log", "error_class": type(error).__name__,
                "version": version("gurobi-logtools"),
                "log_sha256": hashlib.sha256(payload).hexdigest(),
            }
    footer = MIP_FOOTER.search(text)
    # Logtools appends a derived final point when it recognized the tree footer.
    if footer and len(nodes) and nodes.iloc[-1]["Time"] == float(footer[1]):
        nodes = nodes.iloc[:-1]
    rootlp.to_csv(output / "rootlp.csv", index=False)
    nodes.to_csv(output / "nodelog.csv", index=False)
    return {
        "status": "parsed",
        "version": version("gurobi-logtools"),
        "log_sha256": hashlib.sha256(payload).hexdigest(),
        "mip_runtime_printed_s": float(footer[1]) if footer else None,
        "thread_declarations": {
            name: [int(match) for match in re.findall(pattern, text, re.M)]
            for name, pattern in THREADS.items()
        },
        "warnings": re.findall(r"^Warning: ([^\r\n]+)", text, re.M),
        "parser_observations": json.loads(summary.to_json(orient="records", double_precision=15)),
        "rootlp_rows": len(rootlp),
        "nodelog_rows": len(nodes),
    }


def postprocess(args):
    if not re.fullmatch(r"P[0-8]-(?:det|sto)-K[1-6]", args.case):
        raise ValueError("Invalid directory for a case in the result archive.")
    if not str(args.job).isdigit():
        raise ValueError("A numeric Slurm job ID is required.")
    files = read_archive(args.archive, args.sha256, args.case)
    sys.meta_path.insert(0, RejectNativeImports())
    # Keep the selected analysis interpreter's pandas and NumPy, including when
    # optional dependencies were staged in an isolated directory.
    import numpy as np
    import pandas as pd
    if args.parser_path:
        sys.path.insert(0, str(args.parser_path))
    issues = []

    def read(name):
        if name in files:
            try:
                record = json.loads(files[name])
                if isinstance(record, dict):
                    return record
            except (UnicodeError, ValueError):
                pass
            issues.append(name)
        return {}

    request = read("request.json")
    worker = read("summary.json")
    run_status = read("terminal.json")
    allocation = request.get("allocation", {})
    if allocation.get("SLURM_JOB_ID") not in {None, str(args.job)}:
        raise ValueError("Worker and requested Slurm job IDs differ.")
    if request and (
        f"{request.get('profile')}-{request.get('mode')}-K{request.get('K')}" != args.case
    ):
        raise ValueError("Worker request and archived case name differ.")
    slurm = accounting_for(files.get("accounting.txt", b""), str(args.job))
    # A scheduler-level memory stop takes precedence over a partial worker summary.
    solver_summary_supported = (
        slurm["root_state"] == "COMPLETED" and slurm["root_exit_code"] == "0:0"
        and not slurm["oom_observed"] and run_status.get("status") == "collected"
    )
    resources = read("resource-summary.json")
    replication = read("replication.json")
    cgroup = read("cgroup_watermark.json")
    args.output.mkdir()
    log = files.get("gurobi.log")
    analysis = analyze_log(log, args.output) if log else None
    receipt = {
        "schema": "mvp3-terminal-offline-analysis-v1",
        "job": args.job, "case": args.case, "archive": args.archive.name,
        "archive_sha256": args.sha256.lower(),
        "analysis_versions": {"pandas": pd.__version__, "numpy": np.__version__},
        "slurm": slurm,
        "case_identity": {k: request.get(k) for k in ("population", "mode", "K", "profile")},
        "native_status": worker.get("status") if solver_summary_supported else None,
        "terminal_gap_fraction": worker.get("common_relative_gap")
        if solver_summary_supported else None,
        "independent_validation": worker.get("independent_validation")
        if solver_summary_supported else None,
        "resource_summary": resources,
        "cgroup_watermark": cgroup,
        "replication": replication,
        "invalid_json_members": issues,
        "logtools": analysis,
    }
    (args.output / "analysis.json").write_text(
        json.dumps(receipt, indent=2, ensure_ascii=False, allow_nan=False) + "\n",
        encoding="utf-8",
    )
    print(json.dumps({
        "job": args.job, "slurm_state": slurm["root_state"], "oom": slurm["oom_observed"],
        "native_status": receipt["native_status"],
        "logtools_status": analysis["status"] if analysis is not None else "missing_log",
    }))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, required=True)
    parser.add_argument("--sha256", required=True)
    parser.add_argument("--case", required=True)
    parser.add_argument("--job", type=int, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--parser-path", type=Path)
    postprocess(parser.parse_args())


if __name__ == "__main__":
    main()
