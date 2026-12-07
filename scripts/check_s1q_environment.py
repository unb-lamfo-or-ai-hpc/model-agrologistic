"""Read installed metadata for S1-Q; no engine import, license session or scheduler."""

from __future__ import annotations

import argparse
import importlib.abc
import importlib.metadata
import json
import os
import sys
from pathlib import Path

PACKAGES = ("gurobipy", "numpy", "pandas", "openpyxl", "PyYAML", "psutil")
NATIVE = {"gurobipy", "highspy", "pyscipopt", "cplex", "xpress", "mosek"}


class MetadataOnlyGuard(importlib.abc.MetaPathFinder):
    """Fail closed if an environment probe ever starts an engine or child process."""

    def __init__(self):
        self.native_import_attempts = 0
        self.execution_attempts = 0

    def find_spec(self, fullname, path=None, target=None):
        if fullname.split(".")[0] in NATIVE:
            self.native_import_attempts += 1
            raise RuntimeError("Native imports are forbidden in metadata inspection.")
        return None

    def audit(self, event, args):
        if event in {"subprocess.Popen", "os.system", "os.posix_spawn", "os.exec", "os.spawn"}:
            self.execution_attempts += 1
            raise RuntimeError("Child execution is forbidden in metadata inspection.")


def inventory(expected_prefix=None):
    packages = {}
    for name in PACKAGES:
        try:
            packages[name] = importlib.metadata.version(name)
        except importlib.metadata.PackageNotFoundError:
            packages[name] = None
    prefix = Path(sys.prefix).resolve()
    prefix_matches = expected_prefix is None or prefix == Path(expected_prefix).resolve()
    ready = (sys.version_info[:2] == (3, 13) and packages["gurobipy"] == "14.0.0"
             and prefix_matches and all(packages.values()))
    return {
        "schema": "agrologistic-s1q-environment-metadata-v1",
        "status": "metadata_ready_native_compute_check_pending" if ready else "metadata_rejected",
        "python": list(sys.version_info[:3]), "executable": sys.executable,
        "prefix": str(prefix), "expected_prefix_matches": prefix_matches,
        "platform": sys.platform, "conda_environment": (prefix / "conda-meta").is_dir(),
        "packages": packages,
        "allocation_present": bool(os.environ.get("SLURM_JOB_ID")),
        "affinity_cpus": len(os.sched_getaffinity(0)) if hasattr(os, "sched_getaffinity") else None,
        "optimizer_calls": 0, "native_imports": 0, "license_session_opened": False,
        "license_contents_read_or_hashed": False, "scheduler_calls": 0,
        "environment_modified": False,
        "scope": "Distribution metadata only; not native binary/license/compute qualification",
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--expected-prefix", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args(argv)
    guard = MetadataOnlyGuard()
    try:
        if any(name.split(".")[0] in NATIVE for name in sys.modules):
            raise RuntimeError("Use a fresh isolated interpreter.")
        sys.meta_path.insert(0, guard)
        sys.addaudithook(guard.audit)
        report = inventory(args.expected_prefix)
        report["barrier"] = {"native_import_attempts": guard.native_import_attempts,
                             "execution_attempts": guard.execution_attempts}
        if args.output is not None:
            with args.output.open("x", encoding="utf-8") as stream:
                stream.write(json.dumps(report, indent=2, allow_nan=False) + "\n")
        print(json.dumps(report, allow_nan=False))
        return 0 if report["status"] == "metadata_ready_native_compute_check_pending" else 1
    except Exception as exc:
        print(json.dumps({"status": "metadata_rejected", "error_class": type(exc).__name__}))
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
