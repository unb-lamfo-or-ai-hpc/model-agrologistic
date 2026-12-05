"""Qualify the h300 STO/P0/K4 data and estimate the native dimensions without solving."""
from __future__ import annotations

import argparse
import json
import sys
from dataclasses import asdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

H300_BASELINE = "eb66de76a7ed5031be428d437a9f8a1c7aad72e800f8267e36da88678fb2d759"


def qualify(bundle):
    from src.logic.effective_baseline import load_bundle
    from src.logic.experiment_runner import estimate_model_size
    from src.logic.mvp3_chronology import chronological_baseline, require_calendar_order
    from src.logic.mvp3_s1i import KEY, prepare_case, verify_case
    from src.logic.parametric_scenarios import source_identity

    baseline, cfg = load_bundle(bundle, 300, "sto")
    if baseline.metadata["effective_baseline"]["input_sha256"] != H300_BASELINE:
        raise ValueError("The h300 baseline differs from the frozen normalized v2 release.")
    if (len(baseline.warehouses), len(baseline.existing_warehouses),
            len(baseline.candidate_warehouses)) != (300, 146, 154):
        raise ValueError("h300 population split differs from the protocol.")
    corrected, chronology = chronological_baseline(baseline, cfg)
    if (len(corrected.periods), corrected.periods[0], corrected.periods[-1]) != (
        60, "2021-01", "2025-12"
    ):
        raise ValueError("h300 horizon differs from the h215 comparison window.")
    data = prepare_case(corrected, cfg, K=4, profile="P0")
    require_calendar_order(data)
    verify_case(data, cfg)
    estimate = estimate_model_size(data, cfg)
    # The shared estimator predates the third emergency variable family.
    shipping = len(data.warehouses) * estimate.scenario_count * estimate.period_count
    return {
        "schema": "mvp3-s4a-h300-input-preflight-v1",
        "status": "input_qualified_native_resources_pending",
        "case": {"population": 300, "mode": "sto", "profile": "P0", "K": 4,
                 "role": "fixed_K_comparison", "beta": None, "alpha": None},
        "existing": len(data.existing_warehouses),
        "candidates": len(data.candidate_warehouses),
        "baseline_sha256": H300_BASELINE,
        "chronology_sha256": chronology["sha256"],
        "corrected_baseline_sha256": chronology["corrected_input_sha256"],
        "effective_input_sha256": data.metadata[KEY]["effective_input_sha256"],
        "source_sha256": source_identity(),
        "estimate_before_shipping": asdict(estimate),
        "shipping_emergency_columns": shipping,
        "estimated_columns_s1i": estimate.total_variables + shipping,
        "native_rows_nonzeros_measured": False,
        "native_model_built": False,
        "optimizer_called": False,
        "execution_authorized": False,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bundle", required=True, type=Path)
    args = parser.parse_args()
    print(json.dumps(qualify(args.bundle), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
