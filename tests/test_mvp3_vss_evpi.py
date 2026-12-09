"""Solver-free checks of the optional analysis and Linux measurement contract."""
import argparse
import io
import json
import tarfile
from types import SimpleNamespace

import pytest

from scripts import mvp3_vss_evpi as analysis
from scripts import mvp3_vss_evpi_threads as threads
from scripts import run_mvp3_vss_evpi as runner
from src.logic.mvp3_chronology import chronological_baseline
from src.logic.mvp3_s1i import KEY, verify_case
from tests.test_mvp3_chronology import monthly_fixture


def test_weight_primitive_arrays_and_preserve_chronological_contract():
    base, config = monthly_fixture("sto")
    base, _ = chronological_baseline(base, config)
    scenario = base.scenarios[-1]
    ev, det_config = analysis.case_inputs(base, config, "ev")
    ws, ws_config = analysis.case_inputs(base, config, "ws-09", scenario)
    assert (det_config.mode, ws_config.mode) == ("det", "det")
    assert base.scenarios and ev.scenarios == ws.scenarios == []
    assert ev.periods == ws.periods == ["2021-12", "2022-01"]
    assert ev.routes_dd == ws.routes_dd == base.routes_dd
    assert verify_case(ev, det_config)["K"] == verify_case(ws, ws_config)["K"] == 4
    for name in analysis.QUANTITIES:
        base_values = getattr(base, name + "_s")
        for key, value in getattr(ev, name).items():
            assert value == pytest.approx(sum(base.scenario_prob[s] * base_values[s, *key]
                                              for s in base.scenarios))
            assert getattr(ws, name)[key] == base_values[scenario, *key]
    s0, s1, *others = base.scenarios
    base.scenario_prob = {s0: 0.3, s1: 0.7, **dict.fromkeys(others, 0)}
    projected = analysis.expected_inputs(base)
    for key, value in projected.supply.items():
        assert value == pytest.approx(0.3 * base.supply_s[s0, *key] + 0.7 * base.supply_s[s1, *key])


def test_archive_whitelist_and_expected_input(tmp_path, monkeypatch):
    base, config = monthly_fixture("sto")
    base, chronology = chronological_baseline(base, config)
    case, _ = analysis.case_inputs(base, config, "rp")
    result = {
        "cost_breakdown": {"storage": 8}, "flows": [{"ignored": "x" * 10000}],
        "metrics": {"objective_values": {"economic_cost": 11}},
        "metadata": {"gurobi_status_name": "OPTIMAL"},
    }
    files = {
        "chronology": chronology, "case": {"case": case.metadata[KEY]},
        "summary": {
            "mode": "sto", "profile": "P0", "K": 4, "independent_validation": "accepted",
            "has_solution": True, "chronology_sha256": chronology["sha256"], "status": "optimal",
            "objective": 12, "objective_bound": 11, "common_relative_gap": 1 / 12,
        }, "result": result,
    }
    path = tmp_path / "reference.tgz"
    with tarfile.open(path, "w:gz") as archive:
        for field, value in files.items():
            raw = (json.dumps(value, indent=2) + "\n").encode()
            member = tarfile.TarInfo(f"P0-sto-K4/{field}.json")
            member.size = len(raw)
            archive.addfile(member, io.BytesIO(raw))
    with pytest.raises(ValueError, match="SHA-256"):
        analysis.archive_evidence(path, "sto", case)
    monkeypatch.setitem(analysis.ARCHIVES, "sto", (123, analysis.file_sha256(path)))
    observed = analysis.archive_evidence(path, "sto", case)
    assert (observed["upper"], observed["lower"], observed["cost_breakdown_BRL"]) == (
        12, 11, {"storage": 8},
    )
    case.metadata[KEY]["effective_input_sha256"] = "changed"
    with pytest.raises(ValueError, match="derived case"):
        analysis.archive_evidence(path, "sto", case)


def test_streaming_reference_reader_handles_lines_and_values_across_chunks():
    class FragmentedReader(io.BytesIO):
        def read(self, _):
            return super().read(31)

    raw = (json.dumps({"ignore": [3] * 130, "cost_breakdown": {"grain": [2] * 90},
                       "metrics": {"name": "Goiás"}}, indent=2) + "\n").encode()
    result = analysis.reference_result(FragmentedReader(raw), {"cost_breakdown", "metrics"})
    assert result == {"cost_breakdown": {"grain": [2] * 90}, "metrics": {"name": "Goiás"}}


def test_fix_covers_all_six_variable_families_and_rejects_missing_entries():
    variables = {
        f"{name}[{warehouse}]": SimpleNamespace(LB=None, UB=None)
        for name, warehouse in (
            ("open_candidate", "N"), ("candidate_capacity", "N"), ("expand_warehouse", "W"),
            ("expand_capacity", "W"), ("bulkify_warehouse", "W"), ("bulk_capacity", "W"),
        )
    }
    model = SimpleNamespace(getVarByName=variables.get, update=lambda: None)
    data = SimpleNamespace(warehouses=["N", "W"], candidate_warehouses=["N"],
                           max_expand_capacity={"W": 20}, max_bulk_capacity={"W": 10},
                           bulk_eligible_warehouses=["W"])
    config = SimpleNamespace(allow_capacity_expansion=True, allow_bulkification=True)
    plan = {"N": {"open": 1, "candidate_capacity": 3.5}, "W": {
        "expand": 1, "expansion_capacity": 9.5, "bulkify": 1, "bulk_capacity": 7.0,
    }}
    runner.fix_investment(model, data, config, plan)
    assert [(v.LB, v.UB) for v in variables.values()] == [
        (1, 1), (3.5, 3.5), (1, 1), (9.5, 9.5), (1, 1), (7, 7),
    ]
    runner.check_fixed_plan(plan, plan)
    with pytest.raises(ValueError, match="investment differs"):
        runner.check_fixed_plan(plan, {**plan, "N": {**plan["N"], "candidate_capacity": 1}})
    variables.pop("bulk_capacity[W]")
    with pytest.raises(ValueError, match="variable missing"):
        runner.fix_investment(model, data, config, plan)


def evidence(lower, upper, **options):
    return {"lower": lower, "upper": upper, "native_status": "TIME_LIMIT", **options}


def test_weighted_report_is_partial_until_all_ws_scenarios_have_bounds(tmp_path, monkeypatch):
    plan = {"W": {"open": 1}}
    records = {
        "rp": [evidence(18, 20)], "ev": [evidence(12, 13, plan=plan)],
        "eev": [evidence(23, 26)], "ws-01": [evidence(11, 14)],
        "ws-02": [evidence(15, None)],
    }
    manifest = {"sha256": "study", "det_equivalent_components": [],
                "probabilities": {"a": 0.25, "b": 0.75}, "cases": {
                    "rp": {"scenario": None}, "ev": {"scenario": None},
                    "eev": {"scenario": None}, "ws-01": {"scenario": "a"},
                    "ws-02": {"scenario": "b"},
                }}
    monkeypatch.setattr(runner, "entries", lambda _path, _study, name, *_: records[name])
    report = runner.assemble_report(tmp_path, manifest)
    assert report["metrics"]["vss"]["interval_BRL"] == {"lower": 3, "upper": 8}
    assert report["vss_conditional_on_selected_ev_plan"] is True
    assert report["metrics"]["evpi"] == {
        "status": "partial", "interval_BRL": {"lower": None, "upper": 6},
    }
    assert report["components_missing_validated_incumbent"] == ["ws-02"]
    records["ws-02"] = [evidence(15, 16)]
    assert runner.assemble_report(tmp_path, manifest)["metrics"]["evpi"] == {
        "status": "positive", "interval_BRL": {"lower": 2.5, "upper": 6},
    }


def test_receipts_preserve_failed_attempts_and_do_not_mix_eev_plans(tmp_path):
    scope = {"study_sha256": "study", "component": "eev", "input_sha256": "input",
             "ev_plan_sha256": "plan-a"}
    attempt = tmp_path / "eev" / "initial"
    attempt.mkdir(parents=True)
    analysis.write(attempt / "request.json", analysis.seal_record(scope))
    analysis.write(attempt / "terminal.json", {"status": "worker_wall_timeout"})
    study = {"sha256": "study", "cases": {"eev": {"input_sha256": "input"}}}
    assert runner.entries(tmp_path, study, "eev", "plan-b") == []
    assert runner.entries(tmp_path, study, "eev", "plan-a")[0]["status"] == "worker_wall_timeout"


def test_report_starts_no_worker_and_run_refuses_without_ack(tmp_path, monkeypatch):
    def denied(*_args, **_kwargs):
        pytest.fail("unexpected scientific execution")
    monkeypatch.setattr(runner.subprocess, "Popen", denied)
    with pytest.raises(ValueError, match="acknowledgement"):
        runner.run_case(argparse.Namespace(ack=""), tmp_path, {})


def test_proc_observation_walks_children_and_keeps_thread_start_ticks(tmp_path):
    for pid, tid, child in ((400, 400, "450"), (400, 402, ""), (450, 450, "")):
        task = tmp_path / str(pid) / "task" / str(tid)
        task.mkdir(parents=True)
        (task / "children").write_text(child)
        stat = ["0"] * 25
        stat[11], stat[12], stat[19] = "12", "3", str(tid + 20)
        (task / "stat").write_text(f"{tid} (name with ) space) " + " ".join(stat))
    rows, errors = threads.proc_snapshot(400, tmp_path)
    assert errors == 0
    assert rows == [[400, 400, 420, 12, 3], [400, 402, 422, 12, 3], [450, 450, 470, 12, 3]]


def test_thread_coverage_tracks_phase_boundaries_and_tid_reuse(tmp_path):
    trace, progress = tmp_path / "trace.jsonl", tmp_path / "progress.csv"
    phase_start, origin = 0.5, 10.0
    progress.write_text(
        "elapsed_seconds,event,phase\n"
        f"{phase_start},phase_boundary,optimization\n"
        "4.5,phase_boundary,independent_validation\n"
        "6.9,execution_end,independent_validation\n"
    )
    snapshots = [
        (10.0, [[2, 2, 20, 0, 0]]),
        (11.0, [[2, 2, 20, 1, 0], [2, 3, 20, 0, 0]]),
        (12.0, [[2, 2, 20, 51, 0], [2, 3, 20, 20, 5]]),
        (13.0, [[2, 2, 20, 101, 0], [2, 3, 50, 0, 0]]),
        (14.0, [[2, 2, 20, 101, 0], [2, 3, 50, 0, 0]]),
        (15.0, [[2, 2, 20, 110, 0], [2, 3, 50, 0, 0]]),
        (16.0, [[2, 2, 20, 130, 0], [2, 3, 50, 0, 0]]),
    ]
    trace.write_text("".join(
        json.dumps({"start": stamp, "end": stamp, "errors": 0, "threads": rows}) + "\n"
        for stamp, rows in snapshots
    ))
    options = {"clock_ticks_per_second": 100, "interval_seconds": 1.0}
    result = threads.summarize(trace, progress, origin, options)
    phase = result["phases"]["optimization"]
    assert phase["peak_threads_with_cpu"] == 2
    assert (phase["complete_windows"], phase["incomplete_windows"]) == (2, 1)
    assert phase["coverage_fraction"] == 0.5
    assert phase["mean_cpu_equivalents"] == 0.375
    assert phase["observed_cpu_seconds_lower_bound"] == 1.25
    assert result["phases"]["independent_validation"]["peak_threads_with_cpu"] == 1
