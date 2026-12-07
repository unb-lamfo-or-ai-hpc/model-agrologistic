"""Calendar correction, cumulative bounds and inventory algebra; no solver calls."""
import copy
import json
from dataclasses import asdict, fields

import pytest

from scripts import run_mvp3_single_case as runner
from src.logic.effective_baseline import MAP_FIELDS, identity
from src.logic.mvp3_chronology import (
    KEY,
    calendar_months,
    chronological_baseline,
    require_calendar_order,
)
from src.logic.mvp3_s1i import initial_state, prepare_case, verify_case
from src.logic.native_effective import finish_effective_result
from src.logic.parametric_scenarios import source_identity
from src.logic.solution_validation import validate_solution
from tests.test_mvp3_s1i import construct, fixture, plan
from tests.test_native_effective import coefficients


def monthly_fixture(mode):
    def rename(data, _cfg):
        names = {"t": "2022-01", "t2": "2021-12"}
        data.periods = [names[t] for t in data.periods]
        for name in MAP_FIELDS:
            mapping = getattr(data, name)
            setattr(data, name, {
                tuple(names.get(x, x) for x in k) if isinstance(k, tuple) else k: v
                for k, v in mapping.items()
            })
    return fixture(mode, change=rename)


@pytest.mark.parametrize("periods", [[], ["2021-01", "2021-01"], ["2021-00"],
                                     ["2021-13"], ["0000-01"], ["2021-1"],
                                     ["t1"], ["2021-01", "2021-03"]])
def test_ambiguous_or_incomplete_calendar_is_rejected(periods):
    with pytest.raises(ValueError, match="Chronology"):
        calendar_months(periods)


@pytest.mark.parametrize("mode", ["det", "sto"])
def test_only_order_and_provenance_change_and_original_is_untouched(mode):
    base, cfg = monthly_fixture(mode)
    original, original_cfg = copy.deepcopy(base), asdict(cfg)
    fixed, report = chronological_baseline(base, cfg)
    assert base == original and asdict(cfg) == original_cfg
    assert fixed.periods == ["2021-12", "2022-01"]
    for field in fields(base):
        if field.name not in {"periods", "metadata"}:
            assert getattr(fixed, field.name) == getattr(base, field.name), field.name
    assert report["source_input_sha256"] == identity(base, cfg)
    assert report["corrected_input_sha256"] == identity(fixed, cfg)
    assert report["corrected_input_sha256"] != report["source_input_sha256"]
    assert report["backward_edges_removed"] == [["2022-01", "2021-12"]]
    require_calendar_order(fixed)
    with pytest.raises(ValueError, match="once"):
        chronological_baseline(fixed, cfg)
    base.supply[next(iter(base.supply))] += 1
    with pytest.raises(ValueError, match="changed"):
        chronological_baseline(base, cfg)


@pytest.mark.parametrize("mode", ["det", "sto"])
def test_cumulative_supply_and_native_inventory_predecessor_follow_calendar(mode):
    base, cfg = monthly_fixture(mode)
    fixed, _report = chronological_baseline(base, cfg)
    data = prepare_case(fixed, cfg, K=2)
    require_calendar_order(data)
    proof = verify_case(data, cfg)
    scenarios = fixed.scenarios if mode == "sto" else ["deterministic"]
    for s in scenarios:
        def amount(t, s=s):
            return sum(fixed.supply_s[s, o, p, t] if mode == "sto"
                       else fixed.supply[o, p, t] for o in fixed.origins for p in fixed.products)
        initial = sum(fixed.initial_inventory.values())
        assert proof["availability_tonnes"][s]["2021-12"] == initial + amount("2021-12")
        assert proof["availability_tonnes"][s]["2022-01"] == (
            initial + amount("2021-12") + amount("2022-01"))
    model, _built, _ctx, native, _nc = construct(data, cfg)
    for s in native.scenarios:
        for p in native.products:
            row = model.constraints[f"inventory_balance[{s},W,{p},2022-01]"]
            terms, _ = coefficients(row.body)
            assert terms["inventory", (s, "W", p, "2022-01")] == 1
            assert terms["inventory", (s, "W", p, "2021-12")] == -1
            first = model.constraints[f"inventory_balance[{s},W,{p},2021-12]"]
            assert ("inventory", (s, "W", p, "2022-01")) not in coefficients(first.body)[0]


@pytest.mark.parametrize("mode", ["det", "sto"])
def test_validator_reconstructs_positive_carry_in_calendar_order(mode, monkeypatch):
    base, cfg = monthly_fixture(mode)
    fixed, _ = chronological_baseline(base, cfg)
    data, _ctx, result = plan(fixed, cfg, monkeypatch)
    scenario = fixed.scenarios[0] if mode == "sto" else None
    product = fixed.products[0]
    # Hold one tonne in December and send it to the export sink in January.
    for row in result.flows:
        if row.get("scenario") == scenario and row["product"] == product and (
            row["route_type"] == "DC" and row["warehouse"] == "W"
        ):
            if row["period"] == "2021-12" and row["customer"] == "C":
                row["value"] -= 1
            if row["period"] == "2022-01" and row["customer"] == "X":
                row["value"] += 1
    for row in result.inventories:
        if (row.get("scenario"), row["warehouse"], row["product"], row["period"]) == (
            scenario, "W", product, "2021-12"
        ):
            row["value"] = 1
    for row in result.unmet_demand:
        if (row.get("scenario"), row["customer"], row["product"], row["period"]) == (
            scenario, "C", product, "2021-12"
        ):
            row["value"] = 1
    good = validate_solution(data, cfg, result)
    assert good["families"]["inventory_balance"]["failed"] == 0
    # The same vectors fail the balance with the former reversed predecessor.
    old_case = prepare_case(base, cfg)
    bad = validate_solution(old_case, cfg, result)
    assert bad["families"]["inventory_balance"]["failed"] > 0


def test_changed_derivative_order_or_report_is_refused():
    base, cfg = monthly_fixture("det")
    fixed, _ = chronological_baseline(base, cfg)
    fixed.metadata[KEY]["corrected_periods"].reverse()
    with pytest.raises(ValueError, match="changed"):
        require_calendar_order(fixed)
    fixed, _ = chronological_baseline(base, cfg)
    fixed.periods.reverse()
    with pytest.raises(ValueError, match="changed"):
        require_calendar_order(fixed)


@pytest.mark.parametrize("mode", ["det", "sto"])
def test_worker_derives_before_native_seam_and_exports_chronology(mode, tmp_path, monkeypatch):
    import src.logic.effective_baseline as effective
    import src.logic.optimization_gurobipy as native

    base, cfg = monthly_fixture(mode)
    fixed, report = chronological_baseline(base, cfg)
    _data, ctx, result = plan(fixed, cfg, monkeypatch)
    finish_effective_result(ctx, result)
    calls = []

    def no_solver(data, cfg, solver, **_kwargs):
        require_calendar_order(data)
        assert data.periods == ["2021-12", "2022-01"]
        calls.append(data)
        return result

    monkeypatch.setattr(runner, "require_compute", lambda: None)
    monkeypatch.setattr(effective, "load_bundle", lambda *_: (base, cfg))
    monkeypatch.setattr(native, "solve_model_gurobipy", no_solver)
    runner.write(tmp_path/"request.json", {"bundle": "synthetic", "population": 215,
                 "mode": mode, "K": 1, "source_sha256": source_identity()})
    runner.solve(tmp_path)
    assert len(calls) == 1
    assert runner.read(tmp_path/"chronology.json") == report
    assert runner.read(tmp_path/"summary.json")["chronology_sha256"] == report["sha256"]
    ledger = runner.read(tmp_path/"ledger.json")
    assert ledger["modes"][mode]["baseline_input_sha256"] == report["corrected_input_sha256"]
    assert base.periods == ["2022-01", "2021-12"]


def test_v1_ledger_cannot_continue_with_v2_source(tmp_path):
    from src.logic.mathematical_contract import canonical_hash

    ledger = initial_state()
    ledger["source_sha256"] = "74d54774a779ce2e4bdfd84f239b51d5640b0b68f300ca604d606ab72d7f5a8b"
    ledger["sha256"] = canonical_hash({k: v for k, v in ledger.items() if k != "sha256"})
    previous = tmp_path/"v1-ledger.json"
    previous.write_text(json.dumps(ledger))
    with pytest.raises(ValueError, match="source"):
        runner.case_state({"mode": "det", "K": 1, "previous_ledger": str(previous)})
