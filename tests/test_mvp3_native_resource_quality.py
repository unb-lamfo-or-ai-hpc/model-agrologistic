from types import SimpleNamespace

from scripts.summarize_mvp3_resources import summarize
from src.logic.model_config import SolverConfig
from src.logic.resource_telemetry import ResourceSession, gurobi_message


def test_gap_milestones_track_incumbent_and_bound_without_throttling(tmp_path):
    session = ResourceSession(
        tmp_path / "resources",
        SolverConfig(),
        probe=lambda: {"process_tree_rss_bytes": 4096, "root_native_threads": 2},
        native_quality=True,
    )
    callback = SimpleNamespace(
        MIP=1, MIPSOL=2, MESSAGE=3,
        MIP_OBJBST=4, MIP_OBJBND=5, MIPSOL_OBJBST=6, MIPSOL_OBJBND=7,
        MIPSOL_OBJ=8, RUNTIME=9,
    )
    model = SimpleNamespace(cbGet={4: 200, 5: 98, 6: 1e100, 7: 92, 8: 100, 9: 2}.get)
    try:
        session.phase("optimization")
        gurobi_message(model, callback.MIPSOL, callback, session)
        model.cbGet = {4: 100, 5: 96, 9: 3}.get
        gurobi_message(model, callback.MIP, callback, session)
        session.observe_gap("terminal_gap_threshold", incumbent=100, bound=99.5,
                            native_seconds=4)
        session.phase("write_outputs")
    finally:
        session.finish("completed")
    (tmp_path / "gurobi.log").write_text(
        "using up to 32 threads\n  Threads : 29\nThread count was 32\n", encoding="utf-8",
    )
    report = summarize(tmp_path)
    assert [(row["status"], row["native_seconds"]) for row in report["thresholds"]] == [
        ("MIPSOL_gap_threshold", 2.0),
        ("MIP_gap_threshold", 3.0),
        ("terminal_gap_threshold", 4.0),
        ("unobserved_censored", None),
    ]
    assert report["gurobi_log_threads"] == {"header_ceiling": [32], "barrier": [29], "final": [32]}
    optimization = next(row for row in report["phases"] if row["phase"] == "optimization")
    assert optimization["process_tree_rss_bytes"]["sampled_max"] == 4096
    assert optimization["elapsed_seconds"] >= 0


def test_partial_export_keeps_censored_evidence(tmp_path):
    (tmp_path / "summary.json").write_text('{"independent_validation":', encoding="utf-8")
    report = summarize(tmp_path)
    assert report["worker_telemetry_closed"] is False
    assert report["terminal_vector_validation"] is None
    assert all(row["status"] == "unobserved_censored" for row in report["thresholds"])
