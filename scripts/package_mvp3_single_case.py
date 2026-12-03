"""Build the private v2 manual package, copying the original v1 input bytes."""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
V1_SHA256 = "0ca5de5f554f5aa906ad910fd9d7d373d1e8c8ec6992748e98159d97b2612010"


def build(original_package, output):
    from src.logic.mvp3_chronology import SCHEMA
    from src.logic.parametric_scenarios import source_identity

    if hashlib.sha256(original_package.read_bytes()).hexdigest() != V1_SHA256:
        raise ValueError("Use the preserved original scientific v1 package.")
    payload = {p.relative_to(ROOT).as_posix(): p.read_bytes()
               for p in (ROOT / "src").rglob("*.py")}
    for name in ("scripts/run_mvp3_single_case.py", "scripts/npad_mvp3_single_case.sh"):
        payload[name] = (ROOT / name).read_bytes()
    with zipfile.ZipFile(original_package) as source:
        raw_manifest = source.read("inputs/normalized-v2/manifest.json")
        manifest = json.loads(raw_manifest)
        payload["inputs/normalized-v2/manifest.json"] = raw_manifest
        for name, expected in manifest["files"].items():
            if Path(name).name != name:
                raise ValueError("Unexpected original input member.")
            key = "inputs/normalized-v2/" + name
            raw = source.read(key)
            if hashlib.sha256(raw).hexdigest() != expected:
                raise ValueError("Original normalized input bytes differ.")
            payload[key] = raw
    receipt = {
        "schema": "mvp3-single-scientific-case-manual-package-v2",
        "date": "2026-12-01", "base_merge": "d0692bbc656b77c9bb39d6dc98be00f2d3e58201",
        "source_sha256": source_identity(), "predecessor_package_sha256": V1_SHA256,
        "scope": "PRIVATE inputs and source for manual NPAD use; no optimizer executed",
        "never_upload_to_public_repository": True,
        "original_bundle_manifest_sha256": hashlib.sha256(raw_manifest).hexdigest(),
        "original_input_bytes_preserved": True,
        "input_derivation": SCHEMA,
        "derivation": "Explicit in-memory calendar derivative before K; chronology.json exported",
        "files": {name: hashlib.sha256(raw).hexdigest() for name, raw in payload.items()},
        "native_time_limit_seconds": 28800, "job_time_seconds": 43200,
        "cpus_requested": 32, "memory_requested": "192G",
        "fresh_K1_per_mode": True, "reuse_v1_ledger": False,
        "automatic_follow_on": False, "execution_performed": False,
    }
    payload["manual-package.json"] = (json.dumps(receipt, indent=2) + "\n").encode()
    # Exclusive creation preserves all original or already delivered packages.
    with zipfile.ZipFile(output, "x", compression=zipfile.ZIP_DEFLATED) as archive:
        for name, raw in sorted(payload.items()):
            info = zipfile.ZipInfo(name, date_time=(2026, 12, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            archive.writestr(info, raw)
    digest = hashlib.sha256(output.read_bytes()).hexdigest()
    with output.with_suffix(".zip.sha256").open("x", encoding="utf-8") as stream:
        stream.write(f"{digest}  {output.name}\n")
    return {"package": str(output), "sha256": digest, "bytes": output.stat().st_size,
            "members": len(payload), "source_sha256": receipt["source_sha256"],
            "optimizer_calls": 0, "NPAD_actions": 0}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--original-package", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(build(args.original_package, args.output)))
