import csv
from io import StringIO
from math import isclose

import pytest

from src.visualization.workbench import (
    COMPARISONS,
    create_app,
    create_site,
    load_evidence,
    monthly_figure,
    scatter,
)
from src.visualization.workbench_i18n import scenario_label, translator
from src.visualization.workbench_scale import read_scale, state_capacity_figure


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
    assert plotted.layout.autosize is True
    assert plotted.layout.legend.yanchor == "bottom" and plotted.layout.legend.y > 1
    assert plotted.layout.xaxis.automargin and plotted.layout.yaxis.automargin
    assert {case for trace in plotted.data for case in trace.customdata} == set(menu)
    for trace in plotted.data:
        assert all(value >= 0 for value in trace.error_x.array)
        assert all(value >= 0 for value in trace.error_y.arrayminus)
        if "det/P0/K4" in trace.customdata:
            assert trace.marker.size[trace.customdata.index("det/P0/K4")] == 16
    chart = monthly_figure(monthly["det/P0/K4"], "Milho", "deterministic")
    assert chart.layout.autosize is True
    assert chart.layout.legend.yanchor == "bottom" and chart.layout.legend.y > 1
    assert len(chart.data) == 4
    assert chart.data[0].x[0] == "2021-01"
    assert chart.data[0].x[-1] == "2025-12"


def test_dash_serves_layout_styles_and_csv_callback():
    app = create_app()
    client = app.server.test_client()
    assert client.get("/").status_code == 200
    layout = client.get("/_dash-layout").get_json()
    assert "Results and efficiency" in str(layout)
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
    assert len(rows["sto/P0/K2"]["original_archive_sha256"]) == 64
    assert set(rows) == {f"sto/P0/K{k}" for k in range(1, 5)}


def test_locale_routes_and_plan_switch_with_existing_monthly_filters():
    app = create_site()
    client = app.server.test_client()
    for prefix, lang, heading in (
        ("/", "en", "Results and efficiency"),
        ("/pt-br/", "pt-BR", "Resultados e eficiência"),
        ("/es/", "es", "Resultados y eficiencia"),
    ):
        assert f'<html lang="{lang}">'.encode() in client.get(prefix).data
        assert heading in str(client.get(prefix + "_dash-layout").get_json())
        for asset in ("async-dropdown.js", "async-graph.js"):
            response = client.get(prefix + "_dash-component-suites/dash/dcc/" + asset)
            assert response.status_code == 200
            assert "javascript" in response.content_type

    scenario = "oferta_alto__demanda_baixo"
    assert scenario_label(scenario, "en") == "High supply · low demand"
    assert scenario_label(scenario, "pt-BR") == "Oferta alta · demanda baixa"
    assert scenario_label(scenario, "es") == "Oferta alta · demanda baja"

    details_key = next(key for key in app.callback_map if "s9-title.children" in key)
    outputs = [
        {"id": item.component_id, "property": item.component_property}
        for item in app.callback_map[details_key]["output"]
    ]
    choice = client.post(
        "/_dash-update-component",
        json={
            "output": details_key,
            "outputs": outputs,
            "inputs": [{"id": "s9-plan", "property": "value", "value": "det/P0/K2"}],
            "state": [
                {"id": "s9-product", "property": "value", "value": "Soja"},
                {"id": "s9-scenario", "property": "value", "value": "deterministic"},
            ],
            "changedPropIds": ["s9-plan.value"],
        },
    )
    assert choice.status_code == 200
    payload = choice.get_json()["response"]
    assert payload["s9-product"]["value"] == "Soja"
    assert {"label": "Soybean", "value": "Soja"} in payload["s9-product"]["options"]
    assert payload["s9-scenario"]["value"] == "deterministic"
    assert "solver log" in str(payload["s9-resources"])

    def figure_for(case):
        response = client.post(
            "/_dash-update-component",
            json={
                "output": "s9-monthly.figure",
                "outputs": {"id": "s9-monthly", "property": "figure"},
                "inputs": [
                    {"id": "s9-product", "property": "value", "value": "Soja"},
                    {"id": "s9-scenario", "property": "value", "value": "deterministic"},
                    {"id": "s9-plan", "property": "value", "value": case},
                ],
                "state": [],
                "changedPropIds": ["s9-plan.value"],
            },
        )
        assert response.status_code == 200
        return response.get_json()["response"]["s9-monthly"]["figure"]["data"]

    original = figure_for("det/P0/K1")
    updated = figure_for("det/P0/K4")
    assert len(updated[0]["x"]) == 60
    assert any(before["y"] != after["y"] for before, after in zip(original, updated, strict=True))


def test_scale_preserves_h600_residuals_and_reconciled_state_totals():
    cases = read_scale()
    assert [row["case"] for row in cases] == ["h500/K4", "h600/K1", "h700/K1"]
    assert [row["installed_candidates"] for row in cases] == [251, 454, 477]
    assert [row["open_candidates"] for row in cases] == [354, 454, 554]
    assert [row["four_zero"] for row in cases] == [True, False, True]
    h600 = cases[1]
    assert h600["job"] == "2346064"
    assert h600["service_ratio"] < 1.0
    assert isclose(h600["physical_expected"]["domestic"], 2470.7108400194634)
    assert isclose(h600["physical_expected"]["static"], 2601375.2923474056)
    plot = state_capacity_figure(cases, translator("es"), "es")
    assert plot.layout.autosize and plot.layout.xaxis.automargin
    assert plot.layout.legend.yanchor == "bottom"
    assert plot.layout.xaxis.title.text == "Millones de toneladas"
    assert all(
        isclose(sum(trace.x) * 1e6, row["candidate_static_t"])
        for trace, row in zip(plot.data, cases, strict=True)
    )
    client = create_site().server.test_client()
    for prefix, title in (
        ("/", "Agricultural scale"),
        ("/pt-br/", "Escala agrícola"),
        ("/es/", "Escala agrícola"),
    ):
        payload = str(client.get(prefix + "_dash-layout").get_json())
        assert title in payload
        assert all(case in payload for case in ("h500/K4", "h600/K1", "h700/K1"))
        assert "mvp3-sto-p0-scale-comparison.csv" in payload
        assert "2346064" in payload and "2470.7108400194634" in payload
        assert ("99.999635%" if prefix == "/" else "99,999635%") in payload
