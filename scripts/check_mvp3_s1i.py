"""Read-only frozen h215 S1-I input/contract checks; no native model or solve."""

from __future__ import annotations

import argparse
import gc
import json
import platform
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


def check(args):
    from scripts.no_solver_guard import NoSolverGuard

    platform.uname()
    guard = NoSolverGuard()
    guard.install()
    from scripts.prepare_mvp3_t3 import inspect_inputs
    from src.logic.effective_baseline import MAP_FIELDS, identity, load_bundle
    from src.logic.mvp3_s1i import KEY, prepare_case, verify_case
    from src.logic.native_effective import prepare_effective_native, reference_solver_config
    from src.logic.parametric_scenarios import source_identity

    before = inspect_inputs(args.baseline, args.registry, args.bundle)
    source = source_identity()
    rows = []
    for mode in ("det", "sto"):
        baseline, cfg = load_bundle(args.bundle, 215, mode)
        original = identity(baseline, cfg)
        # These are in-memory contract checks, not selected scientific cases.
        controls = [(k, "P0") for k in args.levels] + [(1, "P8")]
        for k, profile in controls:
            if source != source_identity():
                raise ValueError("Source changed during read-only input verification.")
            data = prepare_case(baseline, cfg, K=k, profile=profile)
            extension = verify_case(data, cfg)
            context = prepare_effective_native(data, cfg, reference_solver_config())
            for name in MAP_FIELDS:
                expected = getattr(baseline, name)
                if name in {"max_candidate_capacity", "max_expand_capacity"}:
                    expected = {key: value * k for key, value in expected.items()}
                if getattr(data, name) != expected:
                    raise ValueError("Unexpected S1-I parameter transformation: " + name)
            if extension["reference_candidate_tonnes"] != baseline.max_candidate_capacity:
                raise ValueError("K1 reference changed within the sequence.")
            scenarios = len(data.scenarios) if mode == "sto" else 1
            expected_policies = scenarios * len(data.products) * (2 if profile == "P8" else 0)
            if len(context.rows) != expected_policies or context.s1i != data.metadata[KEY]:
                raise ValueError("Native S1-I context differs.")
            rows.append({
                "mode": mode, "K": k, "profile": profile,
                "source_baseline_sha256": original,
                "effective_input_sha256": identity(data, cfg),
                "s1i_input_sha256": extension["input_sha256"],
                "native_embedding_sha256": context.native_input_sha256,
                "policy_rows": len(context.rows),
                "reference_capacity_count": len(extension["reference_candidate_tonnes"]),
                "availability_values": sum(
                    len(v) for v in extension["availability_tonnes"].values()),
                "unchanged_prices_and_initial_capacities": True,
            })
            print(f"Verified input only: {mode}/{profile}/K{k}", flush=True)
            del data, extension, context
            gc.collect()
        if identity(baseline, cfg) != original:
            raise ValueError("Original input changed.")
        del baseline
        gc.collect()
    after = inspect_inputs(args.baseline, args.registry, args.bundle)
    if before != after or source != source_identity() or guard.blocked:
        raise ValueError("Input/source drift or forbidden activity.")
    report = {
        "schema": "agrologistic-mvp3-s1i-input-check-v1", "status": "accepted",
        "source_sha256": source, "preflight": before, "controls": rows,
        "source_tree": "local_S1I_not_remote_PR167_runtime",
        "optimizer_calls": 0, "native_models_allocated": 0,
        "native_import_attempts": guard.import_blocks,
        "forbidden_execution_attempts": guard.execution_blocks,
        "originals_unchanged": True, "source_consistency_certified": False,
        "scientific_execution_authorized": False, "native_qualification": False,
        "scope": "Frozen v2 input/identity/policy/link assumptions only, not numerical outcomes",
    }
    with args.output.open("x", encoding="utf-8") as stream:
        stream.write(json.dumps(report, indent=2, allow_nan=False) + "\n")
    print(json.dumps({k: v for k, v in report.items() if k not in {"preflight", "controls"}}))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("baseline", "registry", "bundle", "output"):
        parser.add_argument("--" + name, required=True, type=Path)
    parser.add_argument("--levels", nargs="+", type=int, choices=range(1, 7),
                        default=list(range(1, 7)))
    check(parser.parse_args())
