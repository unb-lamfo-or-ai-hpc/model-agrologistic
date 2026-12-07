"""Qualify the chronological STO/P0/K4 scale cases without solving."""
from __future__ import annotations

import argparse
import json
import sys
from dataclasses import asdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

BASELINES = {
    300: "eb66de76a7ed5031be428d437a9f8a1c7aad72e800f8267e36da88678fb2d759",
    400: "899d0d8a0952af75012411f3c785f1fa5ac215417e4a8c8a4b99d0220d34c84f",
    500: "0fa80c3dac61bba7248b1f28821c89944a8f5cede34d3e98b660d7fd2b7a0cfe",
}


def prepare_scale_case(bundle, population, phase=lambda *_: None):
    from src.logic.effective_baseline import load_bundle
    from src.logic.mvp3_chronology import chronological_baseline, require_calendar_order
    from src.logic.mvp3_s1i import prepare_case, verify_case

    phase("load_inputs")
    baseline, cfg = load_bundle(bundle, population, "sto")
    if baseline.metadata["effective_baseline"]["input_sha256"] != BASELINES[population]:
        raise ValueError("The baseline differs from the frozen normalized v2 release.")
    if (
        len(baseline.warehouses), len(baseline.existing_warehouses),
        len(baseline.candidate_warehouses),
    ) != (population, 146, population - 146):
        raise ValueError("Population split differs from the protocol.")
    phase("derive_case")
    corrected, chronology = chronological_baseline(baseline, cfg)
    if (len(corrected.periods), corrected.periods[0], corrected.periods[-1]) != (
        60, "2021-01", "2025-12"
    ):
        raise ValueError("Horizon differs from the h215 comparison window.")
    data = prepare_case(corrected, cfg, K=4, profile="P0")
    require_calendar_order(data)
    verify_case(data, cfg)
    return data, cfg, chronology


def qualify(bundle, population=300):
    from src.logic.experiment_runner import estimate_model_size
    from src.logic.mvp3_s1i import KEY
    from src.logic.parametric_scenarios import source_identity

    data, cfg, chronology = prepare_scale_case(bundle, population)
    estimate = estimate_model_size(data, cfg)
    # The shared estimator predates the third emergency variable family.
    shipping = len(data.warehouses) * estimate.scenario_count * estimate.period_count
    return {
        "schema": f"mvp3-s4a-h{population}-input-preflight-v1",
        "status": "input_qualified_native_resources_pending",
        "case": {"population": population, "mode": "sto", "profile": "P0", "K": 4,
                 "role": "fixed_K_comparison", "beta": None, "alpha": None},
        "existing": len(data.existing_warehouses),
        "candidates": len(data.candidate_warehouses),
        "baseline_sha256": BASELINES[population],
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
    parser.add_argument("--population", type=int, choices=BASELINES, default=300)
    args = parser.parse_args()
    print(json.dumps(qualify(args.bundle, args.population), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
