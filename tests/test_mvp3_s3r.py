"""Scientific accounting cases for the editorial cross-review; no native imports."""

from scripts.review_mvp3_s3r import interval_dominates, stock_lower_bound


def test_export_cap_can_force_final_stock_without_a_terminal_target():
    assert stock_lower_bound(200, 70, 0, 0.5) == 30
    assert stock_lower_bound(100, 70, 0, 0.5) == 0
    assert stock_lower_bound(200, 70, 5, 0.5) == 35


def test_scenario_positive_parts_are_not_the_bound_at_mean_inputs():
    expected_bound = (stock_lower_bound(100, 80, 0, 0.5) + stock_lower_bound(300, 80, 0, 0.5)) / 2
    assert expected_bound == 35
    assert stock_lower_bound(200, 80, 0, 0.5) == 20


def test_service_interval_overlap_prevents_cost_only_dominance():
    a = {
        "economic_lower": 9,
        "economic_upper": 10,
        "service_lower": 0.99,
        "service_upper": 1.01,
        "capacity_lower": 0,
        "capacity_upper": 1,
    }
    b = {
        "economic_lower": 11,
        "economic_upper": 12,
        "service_lower": 0.99,
        "service_upper": 1.01,
        "capacity_lower": 2,
        "capacity_upper": 3,
    }
    assert not interval_dominates(a, b)
    b.update(service_lower=0.90, service_upper=0.95)
    assert interval_dominates(a, b)
