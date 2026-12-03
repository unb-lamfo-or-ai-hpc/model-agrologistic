"""No-solver checks of postprocessing, not another native qualification cohort."""

import io
import json
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from report_mvp3_a1_a5 import admissible, robust_dominates
from synthesize_mvp3_a1_a5 import VectorReader, number, units


def test_exact_sum_does_not_lose_small_terms():
    assert number(units(1e16) + units(1) - units(1e16)) == 1


def test_reader_counts_zeros_but_keeps_tiny_positive_and_negative():
    value = {"flows": [{"value": 0.0}, {"value": 1e-12}, {"value": -1e-12}], "next": []}
    data = json.dumps(value, indent=2).encode()
    counts = Counter()
    rows = list(VectorReader(io.BytesIO(data)).records("flows", counts))
    assert counts["flows"] == 3
    assert [r["value"] for r in rows] == [1e-12, -1e-12]


def test_interval_dominance_respects_service_direction_and_overlap():
    a = {"economic": [9, 10], "service": [0.95, 0.96], "capacity": [1, 2]}
    b = {"economic": [11, 12], "service": [0.90, 0.94], "capacity": [3, 4]}
    assert robust_dominates(a, b)
    assert not robust_dominates(b, a)
    assert not robust_dominates(a, a)
    b["service"] = [0.94, 0.955]
    assert not robust_dominates(a, b)


def test_beta_is_separate_by_product_not_aggregate():
    c = {
        "horizon": [
            {"scenario": "s", "product": "corn", "demand_t": 1000, "positive_unmet_t": 0},
            {"scenario": "s", "product": "soy", "demand_t": 10, "positive_unmet_t": 2},
        ]
    }
    assert not admissible(c, 0.90, None)[0]


def test_alpha_denominator_is_exogenous_supply_only():
    c = {
        "horizon": [
            {
                "scenario": "s",
                "product": "p",
                "supply_t": 100,
                "initial_stock_t": 100,
                "export_t": 70,
            }
        ]
    }
    assert not admissible(c, None, 0.60)[0]
