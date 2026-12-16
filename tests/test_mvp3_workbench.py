import csv
from io import StringIO
from math import isclose

import pytest

from src.visualization.workbench import (
    COMPARISONS,
    create_app,
    load_evidence,
    monthly_figure,
    scatter,
)


@pytest.fixture(scope="module")
def evidence():
    return load_evidence()


def test_h215_views_preserve_reviewed_menus_and_evidence(evidence):
    plans, menus, reuse, runs, monthly = evidence
    assert set(plans) == set(runs) == set(monthly)
    assert len(plans) == 16
    assert len(reuse) == 8
    assert all(set(mode_menus) == set(COMPARISONS) for mode_menus in menus.values())
    assert menus["DET"]["P0"]["det/P0/K1"] == ["det/P0/K2", "det/P0/K4"]
    assert menus["DET"]["P0"]["det/P0/K3"] == []
    assert plans["det/P0/K4"]["opened"] == 69
    assert plans["det/P0/K4"]["installed"] == 65
    assert runs["sto/P0/K2"]["job"] == "2306130"
    assert all(plan["job"] != "2305552" for plan in plans.values())
    assert isclose(plans["sto/P4/K4"]["service"], 99.9764281981, abs_tol=1e-8)
    assert all(isclose(p["investment"] + p["operation"], p["economic"]) for p in plans.values())


def test_chart_selection_intervals_and_monthly_sources(evidence):
    plans, menus, _, _, monthly = evidence
    menu = menus["DET"]["k"]
    plotted = scatter(plans, menu, "det/P0/K4", "DET", "service")
    assert {case for trace in plotted.data for case in trace.customdata} == set(menu)
    for trace in plotted.data:
        assert all(value >= 0 for value in trace.error_x.array)
        assert all(value >= 0 for value in trace.error_y.arrayminus)
        if "det/P0/K4" in trace.customdata:
            assert trace.marker.size[trace.customdata.index("det/P0/K4")] == 16
    chart = monthly_figure(monthly["det/P0/K4"], "Milho", "deterministic")
    assert len(chart.data) == 4
    assert chart.data[0].x[0] == "2021-01"
    assert chart.data[0].x[-1] == "2025-12"


def test_dash_serves_layout_styles_and_csv_callback():
    app = create_app()
    client = app.server.test_client()
    assert client.get("/").status_code == 200
    layout = client.get("/_dash-layout").get_json()
    assert "Resultados e eficiência" in str(layout)
    assert client.get("/assets/workbench.css").status_code == 200
    result = client.post(
        "/_dash-update-component",
        json={
            "output": "s9-csv.data",
            "outputs": {"id": "s9-csv", "property": "data"},
            "inputs": [{"id": "s9-download", "property": "n_clicks", "value": 1}],
            "state": [
                {"id": "s9-mode", "property": "value", "value": "STO"},
                {"id": "s9-menu", "property": "value", "value": "k"},
            ],
            "changedPropIds": ["s9-download.n_clicks"],
        },
    )
    assert result.status_code == 200
    download = result.get_json()["response"]["s9-csv"]["data"]
    assert download["filename"] == "h215-sto-k.csv"
    rows = {r["case"]: r for r in csv.DictReader(StringIO(download["content"]))}
    assert rows["sto/P0/K2"]["job"] == "2306130"
    assert set(rows) == {f"sto/P0/K{k}" for k in range(1, 5)}
