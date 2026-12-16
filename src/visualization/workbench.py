"""Browse accepted h215 evidence in a local Dash application."""

from __future__ import annotations

import argparse
import csv
import json
from collections import defaultdict
from hashlib import file_digest
from pathlib import Path

from scripts.mvp3_figures.figure_data import classify

ROOT = Path(__file__).resolve().parents[2]
EVIDENCE = ROOT / "docs" / "evidence"
SOURCE = EVIDENCE / "mvp3_a1_a5_20261203"
RESOURCE = EVIDENCE / "mvp3_resources_20261205" / "h215_run_resources.csv"
BRL_BN = 1e9
TARGETS = {
    "P0": "sem controles",
    "P1": "β 90%",
    "P2": "β 95%",
    "P3": "α 60%",
    "P4": "α 50%",
    "P5": "β 90% · α 60%",
    "P6": "β 90% · α 50%",
    "P7": "β 95% · α 60%",
    "P8": "β 95% · α 50%",
}
COMPARISONS = {
    "k": "Investimento · K1 a K4 em P0",
    "beta": "Serviço doméstico · β em K1",
    "alpha": "Exportação · α em K4",
    **{key: f"Menu K4 · {key} · {label}" for key, label in TARGETS.items()},
}
INVESTMENT = {
    "opening",
    "candidate_capacity",
    "expansion_fixed",
    "expansion_variable",
    "bulkification_fixed",
    "bulkification_variable",
}
OPERATIONS = {"transport_od", "transport_oc", "transport_dc", "transport_dd", "storage"}
VIEW = {
    "service": "Atendimento doméstico (%)",
    "capacity": "Penalidades de capacidade (R$ bi)",
}
STATES = ("Sem dominador certificado", "Dominada por intervalo")
COLORS = {"DET": "#216451", "STO": "#276b98"}


def csv_rows(path):
    with path.open(newline="", encoding="utf-8-sig") as stream:
        return list(csv.DictReader(stream))


def records(path):
    return json.loads(path.read_bytes())


def load_evidence(source=SOURCE, resources=RESOURCE):
    """Reconcile the workbook-derived comparison with the archived h215 certificates."""
    names = (
        "A5_coordinates_intervals.csv",
        "A4_warehouse_investment_use.csv",
        "A3_cost_components.csv",
        "A2_monthly_product_scenario.csv",
        "robust_policy_menus.json",
        "P5_P8_reuse_certificates.json",
        "summary.json",
    )
    manifest = records(source / "manifest.json")["files"]
    for name in names:
        with (source / name).open("rb") as stream:
            if file_digest(stream, "sha256").hexdigest() != manifest[name]:
                raise ValueError(f"Frozen h215 evidence differs from its manifest: {name}")

    accepted_runs = [row for row in csv_rows(resources) if row["accepted_vector"] == "True"]
    runs = {row["case"]: row for row in accepted_runs}
    reviews = {
        row["case"]: row["archive_sha256"]
        for row in records(source / "summary.json")["diagnostics"]
        if row["original_full_primal_validation"] == "accepted"
    }
    if len(accepted_runs) != len(runs) or reviews != {
        case: row["archive_sha256"] for case, row in runs.items()
    }:
        raise ValueError("Resource records do not match accepted original h215 archives.")
    installed = defaultdict(set)
    for row in csv_rows(source / names[1]):
        if row["is_candidate"] == "True" and float(row["candidate_capacity"]) > 0.0:
            installed[row["case"]].add(row["warehouse"])
    totals = defaultdict(lambda: defaultdict(float))
    for row in csv_rows(source / names[2]):
        part = row["component"]
        group = (
            "investment" if part in INVESTMENT else "operation" if part in OPERATIONS else "penalty"
        )
        totals[row["case"]][group] += float(row["BRL"]) / BRL_BN
    monthly = defaultdict(list)
    for row in csv_rows(source / names[3]):
        monthly[row["case"]].append(row)

    plans = {}
    for row in csv_rows(source / names[0]):
        case = row["case"]
        if case in plans or case not in runs or case not in monthly:
            raise ValueError(f"Unexpected accepted plan identity: {case}")
        costs = totals[case]
        plans[case] = {
            "case": case,
            "label": case.split("/", 1)[1],
            "mode": row["mode"].upper(),
            "job": runs[case]["job"],
            "source_k": int(row["K"]),
            "economic": float(row["economic_cost_BRL"]) / BRL_BN,
            "capacity": float(row["capacity_penalty_BRL"]) / BRL_BN,
            "service": 100 * float(row["aggregate_service_ratio"]),
            "minimum_service": 100 * float(row["minimum_product_scenario_service_ratio"]),
            "economic_low": float(row["economic_lower"]) / BRL_BN,
            "economic_high": float(row["economic_upper"]) / BRL_BN,
            "capacity_low": float(row["capacity_lower"]) / BRL_BN,
            "capacity_high": float(row["capacity_upper"]) / BRL_BN,
            "service_low": 100 * float(row["service_lower"]),
            "service_high": 100 * float(row["service_upper"]),
            "opened": int(row["opened_candidates"]),
            "installed": len(installed[case]),
            "shortage": float(row["expected_positive_unmet_t"]),
            "exports": float(row["expected_export_t"]),
            "static": float(row["expected_static_quantity"]),
            "reception": float(row["expected_reception_quantity"]),
            "shipping": float(row["expected_shipping_quantity"]),
            "investment": costs["investment"],
            "operation": costs["operation"],
            "penalty": costs["penalty"],
            "penalized_objective": sum(costs.values()),
        }
    if len(plans) != 16 or set(plans) != set(runs):
        raise ValueError("Expected the same 16 unique accepted h215 vectors in both sources.")

    menus = {mode: {} for mode in COLORS}
    for item in records(source / names[4]):
        mode, code = item["mode"].upper(), item["target_profile"]
        keys = item["admissible_observed_vectors"]
        if (
            code not in TARGETS
            or code in menus[mode]
            or item["target_K"] != 4
            or any(plans[key]["mode"] != mode or plans[key]["source_k"] > 4 for key in keys)
        ):
            raise ValueError(f"Invalid common menu: {mode}/{code}")
        menu = classify(keys, plans)
        if menu != item["robustly_dominated_by"]:
            raise ValueError(f"Interval classification changed: {mode}/{code}")
        menus[mode][code] = menu
    for mode, groups in menus.items():
        if set(groups) != set(TARGETS):
            raise ValueError(f"Missing common menus: {mode}")
        for key, suffixes in {
            "k": [f"P0/K{k}" for k in range(1, 5)],
            "beta": ["P0/K1", "P1/K1", "P2/K1"],
            "alpha": ["P0/K4", "P3/K4", "P4/K4"],
        }.items():
            prefix = mode.lower()
            groups[key] = classify([f"{prefix}/{suffix}" for suffix in suffixes], plans)
    reuse = records(source / names[5])
    if len(reuse) != 8 or any(
        runs[item["source_case"]]["job"] != str(item["source_job"])
        or item["case"] in plans
        or item["status"] != "accepted_reused_vector"
        for item in reuse
    ):
        raise ValueError("Unexpected h215 certificate reuse.")
    return plans, menus, reuse, runs, monthly


def scatter(plans, menu, selected, mode, metric):
    import plotly.graph_objects as go

    def error(rows, key):
        return {
            "type": "data",
            "symmetric": False,
            "color": "#9bada9",
            "array": [row[f"{key}_high"] - row[key] for row in rows],
            "arrayminus": [row[key] - row[f"{key}_low"] for row in rows],
        }

    plot = go.Figure()
    color = COLORS[mode]
    for dominated, title in enumerate(STATES):
        rows = [plans[k] for k, witnesses in menu.items() if bool(witnesses) == bool(dominated)]
        if not rows:
            continue
        plot.add_scatter(
            x=[r["economic"] for r in rows],
            y=[r[metric] for r in rows],
            customdata=[r["case"] for r in rows],
            text=[r["label"] for r in rows],
            name=title,
            mode="markers",
            marker={
                "color": color,
                "size": [16 if r["case"] == selected else 11 for r in rows],
                "symbol": "circle-open" if dominated else "circle",
                "line": {"color": color, "width": 2},
            },
            error_x=error(rows, "economic"),
            error_y=error(rows, metric),
            hovertemplate="%{text}<br>R$ %{x:.3f} bi<br>%{y:.6f}<extra></extra>",
        )
    plot.update_layout(
        template="simple_white",
        height=330,
        margin={"l": 62, "r": 15, "t": 12, "b": 90},
        font={"family": "Inter, Segoe UI, sans-serif", "color": "#213a34"},
        legend={"orientation": "h", "y": -0.26},
        xaxis_title="Custo econômico (R$ bi)",
        yaxis_title=VIEW[metric],
        uirevision=f"{mode}/{tuple(menu)}",
    )
    plot.update_xaxes(gridcolor="#e9eeeb")
    plot.update_yaxes(gridcolor="#e9eeeb", showgrid=True)
    return plot


def monthly_figure(rows, product, scenario):
    import plotly.graph_objects as go

    subset = sorted(
        (r for r in rows if r["scenario"] == scenario and r["product"] == product),
        key=lambda row: row["period"],
    )
    figure = go.Figure()
    for key, label, color in (
        ("demand_t", "Demanda", "#9f6a39"),
        ("served_t", "Atendimento", "#216451"),
        ("export_t", "Exportação", "#276b98"),
        ("stock_t", "Estoque final", "#734e80"),
    ):
        figure.add_scatter(
            x=[r["period"] for r in subset],
            y=[float(r[key]) / 1e6 for r in subset],
            name=label,
            mode="lines",
            line={"color": color},
        )
    figure.update_layout(
        template="simple_white",
        height=320,
        yaxis_title="Milhões de toneladas",
        legend={"orientation": "h", "y": -0.24},
        margin={"l": 55, "r": 12, "t": 12, "b": 68},
    )
    return figure


def create_app(source=SOURCE, resources=RESOURCE, *, geography_db=None, snapshot=None):
    from dash import Dash, Input, Output, State, ctx, dcc, html

    plans, menus, reuse, runs, monthly = load_evidence(source, resources)
    geo_cases = set()
    if geography_db is not None:
        from . import geography

        info = geography.catalogue(geography_db, snapshot)
        geo_cases = {
            row["id"]
            for row in info["cases"]
            if row["population"] == 215
            and row["status"] == "accepted"
            and not info["metadata"].get("synthetic")
            and row["id"] in runs
            and row.get("original_archive_sha256") == runs[row["id"]]["archive_sha256"]
        }

    app = Dash(__name__, assets_folder=str(Path(__file__).with_name("workbench_assets")))
    app.title = "Agrologistic · Resultados h215"
    app.layout = html.Main(
        [
            html.Header(
                [
                    html.P("MODEL AGROLOGISTIC / MVP3.0", className="project"),
                    html.H1("Resultados e eficiência"),
                    html.P("h215 · soja e milho · janeiro de 2021 a dezembro de 2025"),
                ],
                className="hero",
            ),
            html.Section(
                [
                    html.Div(
                        [
                            field(
                                html,
                                "Modo",
                                dcc.Dropdown(list(COLORS), "DET", id="s9-mode", clearable=False),
                            ),
                            field(
                                html,
                                "Comparação",
                                dcc.Dropdown(COMPARISONS, "k", id="s9-menu", clearable=False),
                            ),
                            field(
                                html, "Plano em foco", dcc.Dropdown(id="s9-plan", clearable=False)
                            ),
                        ],
                        className="filters",
                    ),
                    html.P(id="s9-scope", className="aside", role="status"),
                ],
                className="section",
            ),
            html.Div(
                [
                    card(html, "Custo e atendimento", dcc.Graph(id="s9-service")),
                    card(html, "Custo e capacidade", dcc.Graph(id="s9-capacity")),
                ],
                className="panels",
            ),
            html.Section(
                [
                    html.Div(
                        [
                            html.H2("Planos da comparação"),
                            html.Button("Baixar CSV", id="s9-download", n_clicks=0),
                        ],
                        className="section-heading",
                    ),
                    dcc.Download(id="s9-csv"),
                    html.Div(id="s9-table", className="scroll"),
                    html.Details(
                        [
                            html.Summary("Como interpretar a dominância"),
                            html.P(
                                "Comparamos custo econômico, serviço e penalidades de capacidade. "
                                "Há dominância quando o pior limite de um plano é pelo menos tão "
                                "favorável quanto o melhor limite do outro em todos os critérios "
                                "e estritamente melhor em um deles. Sobreposições podem impedir "
                                "uma conclusão. Os intervalos vêm da reconstrução dos vetores."
                            ),
                        ]
                    ),
                ],
                className="section",
            ),
            html.Section(
                [
                    html.H2(id="s9-title"),
                    html.Div(id="s9-detail", className="detail-grid"),
                    dcc.Tabs(
                        [
                            dcc.Tab(
                                label="Séries mensais",
                                children=[
                                    html.Div(
                                        [
                                            field(
                                                html,
                                                "Produto",
                                                dcc.Dropdown(id="s9-product", clearable=False),
                                            ),
                                            field(
                                                html,
                                                "Cenário",
                                                dcc.Dropdown(id="s9-scenario", clearable=False),
                                            ),
                                        ],
                                        className="filters monthly-filters",
                                    ),
                                    dcc.Graph(id="s9-monthly"),
                                ],
                            ),
                            dcc.Tab(
                                label="Recursos computacionais",
                                children=html.Div(id="s9-resources"),
                            ),
                            dcc.Tab(label="Mapa", children=html.Div(id="s9-map")),
                        ]
                    ),
                ],
                className="section",
            ),
        ]
    )

    @app.callback(
        Output("s9-plan", "options"),
        Output("s9-plan", "value"),
        Input("s9-mode", "value"),
        Input("s9-menu", "value"),
        Input("s9-service", "clickData"),
        Input("s9-capacity", "clickData"),
    )
    def focus(mode, comparison, service_click, capacity_click):
        menu = menus[mode][comparison]
        click = {"s9-service": service_click, "s9-capacity": capacity_click}.get(ctx.triggered_id)
        chosen = ((click or {}).get("points") or [{}])[0].get("customdata")
        default = f"{mode.lower()}/P0/K4"
        selected = chosen if chosen in menu else default if default in menu else next(iter(menu))
        return [{"label": plans[k]["label"], "value": k} for k in menu], selected

    @app.callback(
        Output("s9-scope", "children"),
        Output("s9-service", "figure"),
        Output("s9-capacity", "figure"),
        Output("s9-table", "children"),
        Input("s9-mode", "value"),
        Input("s9-menu", "value"),
        Input("s9-plan", "value"),
    )
    def comparison_view(mode, comparison, selected):
        menu = menus[mode][comparison]
        scope = (
            "Menu de admissibilidade no K4. O K original e o job de cada vetor são preservados."
            if comparison in TARGETS
            else "Sensibilidade controlada entre os vetores observados."
        )
        compare = []
        for case, witnesses in menu.items():
            plan = plans[case]
            status = ", ".join(plans[w]["label"] for w in witnesses) if witnesses else STATES[0]
            compare.append(
                html.Tr(
                    [
                        html.Th(plan["label"], scope="row"),
                        html.Td(plan["job"]),
                        html.Td(number(plan["economic"])),
                        html.Td(number(plan["service"], 5)),
                        html.Td(number(plan["capacity"])),
                        html.Td(f"Dominada por {status}" if witnesses else status),
                    ],
                    className="selected" if case == selected else None,
                )
            )
        table = html.Table(
            [
                html.Thead(
                    html.Tr(
                        [
                            html.Th(h, scope="col")
                            for h in (
                                "Plano",
                                "Job",
                                "Custo (R$ bi)",
                                "Serviço (%)",
                                "Penalidades de capacidade (R$ bi)",
                                "Dominância por intervalo",
                            )
                        ]
                    )
                ),
                html.Tbody(compare),
            ]
        )
        return scope, *(scatter(plans, menu, selected, mode, metric) for metric in VIEW), table

    @app.callback(
        Output("s9-title", "children"),
        Output("s9-detail", "children"),
        Output("s9-product", "options"),
        Output("s9-product", "value"),
        Output("s9-scenario", "options"),
        Output("s9-scenario", "value"),
        Output("s9-resources", "children"),
        Output("s9-map", "children"),
        Input("s9-plan", "value"),
        prevent_initial_call=True,
    )
    def details(case):
        from dash.exceptions import PreventUpdate

        if case not in plans:
            raise PreventUpdate
        plan, run, rows = plans[case], runs[case], monthly[case]
        products = sorted({r["product"] for r in rows})
        scenarios = sorted({r["scenario"] for r in rows})
        metrics = [
            (
                "Candidatos com abertura / capacidade positiva",
                f"{plan['opened']} / {plan['installed']}",
            ),
            (
                "Investimento / custo operacional",
                f"R$ {number(plan['investment'])} / {number(plan['operation'])} bi",
            ),
            ("Total penalizado", f"R$ {number(plan['penalized_objective'])} bi"),
            ("Menor atendimento por produto e cenário", f"{number(plan['minimum_service'], 5)}%"),
            (
                "Demanda não atendida / exportação",
                f"{number(plan['shortage'])} / {number(plan['exports'])} t",
            ),
            ("Excesso de armazenagem", f"{number(plan['static'])} t-período"),
            (
                "Excesso de recepção / expedição",
                f"{number(plan['reception'])} / {number(plan['shipping'])} t",
            ),
        ]
        linked = [r["case"].split("/", 1)[1] for r in reuse if r["source_case"] == case]
        if linked:
            metrics.append(("Políticas com reutilização certificada", ", ".join(linked)))
        resource_rows = [
            ("Construção", "model_build_s", "s"),
            ("Otimização", "optimization_wall_s", "s"),
            ("Extração", "result_extraction_s", "s"),
            ("Validação", "validation_only_s", "s"),
            ("Exportação", "export_only_s", "s"),
            ("MaxRSS do passo Slurm", "slurm_step_MaxRSS_GiB", "GiB"),
            ("Memória declarada pelo Gurobi", "gurobi_peak_memory_decimal_GB", "GB"),
            ("Limite de threads reportado", "gurobi_threads_up_to", ""),
            ("Threads reportadas ao final", "gurobi_threads_final", ""),
            ("Gap terminal reportado", "terminal_gap_pct", "%"),
            ("Tempo observado até gap de 10%", "Q10_observed_s", "s"),
            ("Tempo observado até gap de 5%", "Q05_observed_s", "s"),
            ("Tempo observado até gap de 1%", "Q01_observed_s", "s"),
            ("Tempo observado até gap de 0,01%", "Q001_observed_s", "s"),
        ]
        resource_view = html.Div(
            [
                html.P(
                    f"Job {plan['job']} · estado nativo: {run['native_status']}. "
                    "As medições disponíveis variam entre os jobs.",
                    className="aside",
                ),
                html.Div(
                    [
                        metric(
                            html,
                            label,
                            f"{number(float(run[key]))} {unit}".strip()
                            if run[key]
                            else "Sem medição",
                        )
                        for label, key, unit in resource_rows
                    ],
                    className="detail-grid",
                ),
            ]
        )
        map_view = html.P(
            "Mapa indisponível para este plano no snapshot geográfico local.", className="aside"
        )
        if case in geo_cases:
            definition = geography.figure_definition(
                geography_db, snapshot, population=215, case_id=case
            )
            map_view = dcc.Graph(figure=geography.plotly_figure(definition))
        return (
            f"{plan['mode']} · {plan['label']}",
            [metric(html, *item) for item in metrics],
            products,
            products[0],
            scenarios,
            scenarios[0],
            resource_view,
            map_view,
        )

    @app.callback(
        Output("s9-monthly", "figure"),
        Input("s9-product", "value"),
        Input("s9-scenario", "value"),
        State("s9-plan", "value"),
    )
    def time_series(product, scenario, case):
        return monthly_figure(monthly.get(case, []), product, scenario)

    @app.callback(
        Output("s9-csv", "data"),
        Input("s9-download", "n_clicks"),
        State("s9-mode", "value"),
        State("s9-menu", "value"),
        prevent_initial_call=True,
    )
    def download(_, mode, comparison):
        def emit(stream):
            menu = menus[mode][comparison]
            keys = list(next(iter(plans.values()))) + ["comparison", "target_k", "dominated_by"]
            writer = csv.DictWriter(stream, keys)
            writer.writeheader()
            writer.writerows(
                {
                    **plans[k],
                    "comparison": comparison,
                    "target_k": 4 if comparison in TARGETS else "",
                    "dominated_by": " | ".join(witnesses),
                }
                for k, witnesses in menu.items()
            )

        return dcc.send_string(emit, f"h215-{mode.lower()}-{comparison.lower()}.csv")

    return app


def number(value, digits=3):
    if value != 0 and abs(value) < 10**-digits:
        return f"{value:.{digits}e}".replace(".", ",")
    return f"{value:,.{digits}f}".translate(str.maketrans({",": ".", ".": ","}))


def field(html, title, control):
    return html.Div([html.Label(title, htmlFor=control.id), control])


def metric(html, label, value):
    return html.Div([html.Span(label), html.Strong(value)], className="metric")


def card(html, title, graph):
    return html.Section([html.H2(title), graph], className="section graph-card")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8050)
    parser.add_argument("--geography-db", type=Path)
    parser.add_argument("--snapshot")
    args = parser.parse_args(argv)
    if bool(args.geography_db) != bool(args.snapshot):
        parser.error("--geography-db and --snapshot are required together")
    create_app(geography_db=args.geography_db, snapshot=args.snapshot).run(
        host="127.0.0.1",
        port=args.port,
        debug=False,
    )


if __name__ == "__main__":
    main()
