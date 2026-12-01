"""Package public-only NPAD source locally; never connect, submit or start a solver."""

from __future__ import annotations

import argparse
import json
import platform
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
NPAD_LICENSE = "/home/vrrcelestino/model-agrologistic/secrets/gurobi.lic"
NPAD_WORKSPACE = "/home/vrrcelestino/model-agrologistic-mvp30"
EXTRAS = ("scripts/check_s1q_environment.py", "scripts/npad_s1q_public_job.sh",
          "scripts/npad_s1q_operator.sh")


def prepare(output):
    from scripts import qualify_s1q_native as runtime

    source = runtime.snapshot(ROOT)
    checks = runtime.analytical_checks()
    plan = runtime.plan_record(source, NPAD_LICENSE)
    payload = {**source, **{name: (ROOT / name).read_bytes() for name in EXTRAS}}
    manifest = {
        "schema": "agrologistic-s1q-npad-public-source-v1", "status": "prepared_no_remote_action",
        "runtime_files": len(source), "files": {name: runtime.sha(raw)
                                                  for name, raw in payload.items()},
        "expected_remote_plan_sha256": runtime.sha(runtime.encoded(plan)),
        "source_sha256": plan["source_sha256"], "limits": plan["limits"],
        "preparation_assertions": len(checks), "remote_native_environment_verified": False,
        "target_workspace": NPAD_WORKSPACE,
        "target_claim": NPAD_WORKSPACE + "/.mvp3-s1q-public-20261130-v2",
        "target_stage": NPAD_WORKSPACE + "/.mvp3-s1q-public-source-20261130-v2",
        "execution_authorized": False, "native_calls": 0, "new_hpc_jobs": 0,
        "target_environment": "/home/vrrcelestino/venv313_g14",
        "license_path_only": NPAD_LICENSE,
    }
    if source != runtime.snapshot(ROOT):
        raise ValueError("Source drift during public bundle preparation.")
    output = Path(output)
    with zipfile.ZipFile(output, "x", zipfile.ZIP_DEFLATED) as archive:
        for name, raw in sorted(payload.items()):
            archive.writestr(name, raw)
        archive.writestr("bundle-manifest.json", runtime.encoded(manifest))
        archive.writestr("expected-plan.json", runtime.encoded(plan))
    result = {**manifest, "archive_sha256": runtime.sha(output.read_bytes())}
    runtime.write_new(output.with_suffix(".manifest.json"), result)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    platform.uname()
    from scripts.no_solver_guard import NoSolverGuard

    guard = NoSolverGuard()
    guard.install()
    result = prepare(args.output)
    if guard.blocked:
        raise ValueError("Public packaging attempted a native import or execution.")
    print(json.dumps({key: value for key, value in result.items() if key != "files"}))


if __name__ == "__main__":
    main()
