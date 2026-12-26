"""Browse accepted h215 evidence in a local Dash application."""

from __future__ import annotations

import argparse
import csv
import json
from collections import defaultdict
from functools import partial
from hashlib import file_digest
from pathlib import Path

from scripts.mvp3_figures.figure_data import classify

from .workbench_i18n import LOCALES, scenario_label, translator
from .workbench_scale import comparison_section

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
GAP_EVIDENCE = {
    "rounded_log": "linha do log",
    "terminal_certificate": "certificado terminal",
    "not_certified_in_retained_records": "Sem comprovação no registro",
}
STATES = ("Sem dominador certificado", "Dominada por intervalo")
COLORS = {"DET": "#216451", "STO": "#276b98"}
DOMINANCE_HELP = (
    "Comparamos custo econômico, serviço e penalidades de capacidade. "
    "Há dominância quando o pior limite de um plano é pelo menos tão "
    "favorável quanto o melhor limite do outro em todos os critérios "
    "e estritamente melhor em um deles. Sobreposições podem impedir "
    "uma conclusão. Os intervalos vêm da reconstrução dos vetores."
)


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


def scatter(plans, menu, selected, mode, metric, locale="en"):
    import plotly.graph_objects as go

    tr = translator(locale)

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
            name=tr(title),
            mode="markers",
            marker={
                "color": color,
                "size": [16 if r["case"] == selected else 11 for r in rows],
                "symbol": "circle-open" if dominated else "circle",
                "line": {"color": color, "width": 2},
            },
            error_x=error(rows, "economic"),
            error_y=error(rows, metric),
            hovertemplate=(
                f"{mode} · %{{text}}<br>{tr('Custo econômico (R$ bi)')}: %{{x:.3f}}"
                f"<br>{tr(VIEW[metric])}: %{{y:.6f}}<extra></extra>"
            ),
        )
    plot.update_layout(
        template="simple_white",
        autosize=True,
        margin={"l": 64, "r": 16, "t": 64, "b": 54},
        font={"family": "Inter, Segoe UI, sans-serif", "color": "#213a34"},
        legend={"orientation": "h", "x": 0, "y": 1.03, "yanchor": "bottom"},
        xaxis_title=tr("Custo econômico (R$ bi)"),
        yaxis_title=tr(VIEW[metric]).replace(" (", "<br>(", 1),
        separators=".," if locale == "en" else ",.",
        uirevision=f"{mode}/{tuple(menu)}",
    )
    plot.update_xaxes(gridcolor="#e9eeeb", automargin=True, title_standoff=10)
    plot.update_yaxes(gridcolor="#e9eeeb", showgrid=True, automargin=True, title_standoff=10)
    return plot


def monthly_figure(rows, product, scenario, locale="en"):
    import plotly.graph_objects as go

    tr = translator(locale)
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
            name=tr(label),
            mode="lines",
            line={"color": color},
        )
    figure.update_layout(
        template="simple_white",
        autosize=True,
        yaxis_title=tr("Milhões de toneladas"),
        separators=".," if locale == "en" else ",.",
        legend={"orientation": "h", "x": 0, "y": 1.03, "yanchor": "bottom"},
        margin={"l": 58, "r": 16, "t": 72, "b": 46},
    )
    figure.update_xaxes(automargin=True)
    figure.update_yaxes(automargin=True, title_standoff=10)
    return figure


def create_app(
    source=SOURCE,
    resources=RESOURCE,
    *,
    geography_db=None,
    snapshot=None,
    locale="en",
    server=True,
    evidence=None,
):
    from dash import Dash, Input, Output, State, ctx, dcc, html

    tr = translator(locale)
    fmt = partial(number, locale=locale)
    plans, menus, reuse, runs, monthly = evidence or load_evidence(source, resources)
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

    app = Dash(
        __name__,
        server=server,
        url_base_pathname=LOCALES[locale][1],
        assets_folder=str(Path(__file__).with_name("workbench_assets")),
    )
    app.title = f"Agrologistic · {tr('Resultados h215')}"
    app.index_string = app.index_string.replace("<html>", f'<html lang="{locale}">', 1)
    labels = {
        code: f"{tr('Menu K4')} · {code} · {tr(TARGETS[code])}" if code in TARGETS else tr(label)
        for code, label in COMPARISONS.items()
    }
    app.layout = html.Main(
        [
            html.Header(
                [
                    html.Div(
                        [
                            html.P("MODEL AGROLOGISTIC / MVP3.0", className="project"),
                            html.Nav(
                                [
                                    html.A(
                                        name,
                                        href=path,
                                        lang=code,
                                        **({"aria-current": "page"} if code == locale else {}),
                                    )
                                    for code, (name, path) in LOCALES.items()
                                ],
                                className="language-bar",
                                **{"aria-label": tr("Idioma da interface")},
                            ),
                        ],
                        className="hero-top",
                    ),
                    html.H1(tr("Resultados e eficiência")),
                    html.P(tr("Soja e milho · janeiro de 2021 a dezembro de 2025")),
                ],
                className="hero",
            ),
            html.Nav(
                [
                    html.A(tr("Resultados h215"), href="#s9-h215"),
                    html.A(tr("Escala agrícola"), href="#s9-scale"),
                ],
                className="results-nav",
                **{"aria-label": tr("Seções de resultados")},
            ),
            html.Section(
                [
                    html.Div(
                        [
                            field(
                                html,
                                tr("Modo"),
                                dcc.Dropdown(list(COLORS), "DET", id="s9-mode", clearable=False),
                            ),
                            field(
                                html,
                                tr("Comparação"),
                                dcc.Dropdown(labels, "k", id="s9-menu", clearable=False),
                            ),
                            field(
                                html,
                                tr("Plano em foco"),
                                dcc.Dropdown(id="s9-plan", clearable=False),
                            ),
                        ],
                        className="filters",
                    ),
                    html.P(id="s9-scope", className="aside", role="status"),
                ],
                className="section",
                id="s9-h215",
            ),
            html.Div(
                [
                    card(html, tr("Custo e atendimento"), graph(html, dcc, "s9-service")),
                    card(html, tr("Custo e capacidade"), graph(html, dcc, "s9-capacity")),
                ],
                className="panels",
            ),
            html.Section(
                [
                    html.Div(
                        [
                            html.H2(tr("Planos da comparação")),
                            html.Button(tr("Baixar CSV"), id="s9-download", n_clicks=0),
                        ],
                        className="section-heading",
                    ),
                    dcc.Download(id="s9-csv"),
                    html.Div(id="s9-table", className="scroll"),
                    html.Details(
                        [
                            html.Summary(tr("Como interpretar a dominância")),
                            html.P(tr(DOMINANCE_HELP)),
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
                                label=tr("Séries mensais"),
                                children=[
                                    html.Div(
                                        [
                                            field(
                                                html,
                                                tr("Produto"),
                                                dcc.Dropdown(id="s9-product", clearable=False),
                                            ),
                                            field(
                                                html,
                                                tr("Cenário"),
                                                dcc.Dropdown(id="s9-scenario", clearable=False),
                                            ),
                                        ],
                                        className="filters monthly-filters",
                                    ),
                                    graph(html, dcc, "s9-monthly"),
                                ],
                            ),
                            dcc.Tab(
                                label=tr("Recursos computacionais"),
                                children=html.Div(id="s9-resources"),
                            ),
                            dcc.Tab(label=tr("Mapa"), children=html.Div(id="s9-map")),
                        ]
                    ),
                ],
                className="section",
            ),
            comparison_section(html, dcc, tr, fmt, locale),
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
            f"{comparison} · {tr(TARGETS[comparison])}. "
            + tr("O menu adota K4 e mostra o K original de cada vetor.")
            if comparison in TARGETS
            else tr("Sensibilidade controlada entre os vetores observados.")
        )
        scope = scope + " " + tr("Selecione um ponto ou um plano para ver seus detalhes.")
        compare = []
        for case, witnesses in menu.items():
            plan = plans[case]
            status = (
                tr("Dominada por") + " " + ", ".join(plans[w]["label"] for w in witnesses)
                if witnesses
                else tr(STATES[0])
            )
            compare.append(
                html.Tr(
                    [
                        html.Th(plan["label"], scope="row"),
                        html.Td(plan["job"]),
                        html.Td(fmt(plan["economic"])),
                        html.Td(fmt(plan["service"], 5)),
                        html.Td(fmt(plan["capacity"])),
                        html.Td(status),
                    ],
                    className="selected" if case == selected else None,
                )
            )
        table = html.Table(
            [
                html.Thead(
                    html.Tr(
                        [
                            html.Th(tr(h), scope="col")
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
        return (
            scope,
            *(scatter(plans, menu, selected, mode, metric, locale) for metric in VIEW),
            table,
        )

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
        State("s9-product", "value"),
        State("s9-scenario", "value"),
        prevent_initial_call=True,
    )
    def details(case, selected_product, selected_scenario):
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
                f"{fmt(plan['investment'])} / {fmt(plan['operation'])} {tr('R$ bi')}",
            ),
            ("Total penalizado", f"{fmt(plan['penalized_objective'])} {tr('R$ bi')}"),
            ("Menor atendimento por produto e cenário", f"{fmt(plan['minimum_service'], 5)}%"),
            (
                "Demanda não atendida / exportação",
                f"{fmt(plan['shortage'])} / {fmt(plan['exports'])} t",
            ),
            ("Excesso de armazenagem", f"{fmt(plan['static'])} {tr('t-período')}"),
            (
                "Excesso de recepção / expedição",
                f"{fmt(plan['reception'])} / {fmt(plan['shipping'])} t",
            ),
        ]
        linked = [r["case"].split("/", 1)[1] for r in reuse if r["source_case"] == case]
        if linked:
            metrics.append(("Políticas com reutilização certificada", ", ".join(linked)))
        phase_rows = [
            ("Leitura de entradas", "input_load_s", "s"),
            ("Construção", "model_build_s", "s"),
            ("Otimização", "optimization_wall_s", "s"),
            ("Extração", "result_extraction_s", "s"),
            ("Validação", "validation_only_s", "s"),
            ("Exportação de resultados", "export_only_s", "s"),
        ]
        run_rows = [
            ("Tempo total no Slurm", "slurm_elapsed_s", "s"),
            ("MaxRSS do passo Slurm", "slurm_step_MaxRSS_GiB", "GiB"),
            ("Pico de memória do Gurobi", "gurobi_peak_memory_decimal_GB", "GB"),
            ("CPUs alocadas pelo Slurm", "slurm_allocation_cpus", ""),
            ("Limite de threads reportado", "gurobi_threads_up_to", ""),
            ("Threads de barreira reportadas", "gurobi_barrier_threads", ""),
            ("Threads reportadas ao final", "gurobi_threads_final", ""),
            ("Gap terminal reportado", "terminal_gap_pct", "%"),
        ]
        gap_rows = []
        for key, threshold in (("Q10", 10), ("Q05", 5), ("Q01", 1), ("Q001", 0.01)):
            value, basis = run[f"{key}_observed_s"], run[f"{key}_basis"]
            method = tr(GAP_EVIDENCE.get(basis, basis))
            value_text = (
                f"{fmt(float(value), 0)} s · {method}"
                if value
                else (tr("Sem comprovação no registro"))
            )
            gap_rows.append(
                metric(html, f"{fmt(threshold, 0 if threshold >= 1 else 2)}%", value_text)
            )
        resource_view = html.Div(
            [
                html.P(
                    f"Job {plan['job']} · {tr('estado nativo')}: {run['native_status']}.",
                    className="aside",
                ),
                resource_group(html, "Tempos por fase", run, phase_rows, tr, fmt),
                resource_group(html, "Memória e paralelismo do job", run, run_rows, tr, fmt),
                html.P(
                    tr(
                        "MaxRSS é a memória residente do passo Slurm. O pico do Gurobi "
                        "usa o alocador do solver. CPUs alocadas e threads declaradas "
                        "descrevem recursos diferentes."
                    ),
                    className="aside",
                ),
                html.H3(tr("Tempo de solver até os limiares de gap"), className="resource-heading"),
                html.Div(gap_rows, className="detail-grid"),
            ]
        )
        map_view = html.P(
            tr("Mapa indisponível para este plano no snapshot geográfico local."), className="aside"
        )
        if case in geo_cases:
            definition = geography.figure_definition(
                geography_db, snapshot, population=215, case_id=case
            )
            map_view = dcc.Graph(
                figure=geography.plotly_figure(definition),
                config={"displayModeBar": False},
            )
        return (
            f"{plan['mode']} · {plan['label']}",
            [metric(html, tr(label), value) for label, value in metrics],
            [{"label": tr(product), "value": product} for product in products],
            selected_product if selected_product in products else products[0],
            [
                {"label": scenario_label(scenario, locale), "value": scenario}
                for scenario in scenarios
            ],
            selected_scenario if selected_scenario in scenarios else scenarios[0],
            resource_view,
            map_view,
        )

    @app.callback(
        Output("s9-monthly", "figure"),
        Input("s9-product", "value"),
        Input("s9-scenario", "value"),
        Input("s9-plan", "value"),
    )
    def time_series(product, scenario, case):
        return monthly_figure(monthly.get(case, []), product, scenario, locale)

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
            keys = list(next(iter(plans.values()))) + [
                "comparison",
                "target_k",
                "dominated_by",
                "original_archive_sha256",
            ]
            writer = csv.DictWriter(stream, keys)
            writer.writeheader()
            writer.writerows(
                {
                    **plans[k],
                    "comparison": comparison,
                    "target_k": 4 if comparison in TARGETS else "",
                    "dominated_by": " | ".join(witnesses),
                    "original_archive_sha256": runs[k]["archive_sha256"],
                }
                for k, witnesses in menu.items()
            )

        return dcc.send_string(emit, f"h215-{mode.lower()}-{comparison.lower()}.csv")

    return app


def number(value, digits=3, *, locale="en"):
    result = (
        f"{value:.{digits}e}"
        if value != 0 and abs(value) < 10**-digits
        else (f"{value:,.{digits}f}")
    )
    return result if locale == "en" else result.translate(str.maketrans({",": ".", ".": ","}))


def field(html, title, control):
    return html.Fieldset([html.Legend(title), control], className="filter-field")


def metric(html, label, value):
    return html.Div([html.Span(label), html.Strong(value)], className="metric")


def resource_group(html, title, run, rows, tr, fmt):
    return html.Section(
        [
            html.H3(tr(title), className="resource-heading"),
            html.Div(
                [
                    metric(
                        html,
                        tr(label),
                        f"{fmt(float(run[key]), 0 if not unit else 3)} {unit}".strip()
                        if run[key]
                        else tr("Sem medição"),
                    )
                    for label, key, unit in rows
                ],
                className="detail-grid",
            ),
        ]
    )


def card(html, title, graph):
    return html.Section([html.H2(title), graph], className="section graph-card")


def graph(html, dcc, name):
    return html.Div(
        dcc.Graph(
            id=name,
            className="workbench-chart",
            responsive=True,
            style={"height": "100%", "width": "100%"},
            config={"displayModeBar": False},
        ),
        className="chart-frame",
    )


def create_site(**kwargs):
    from flask import Flask

    server = Flask(__name__)
    evidence = load_evidence()
    apps = {
        locale: create_app(locale=locale, evidence=evidence, server=server, **kwargs)
        for locale in LOCALES
    }
    return apps["en"]


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8050)
    parser.add_argument("--geography-db", type=Path)
    parser.add_argument("--snapshot")
    args = parser.parse_args(argv)
    if bool(args.geography_db) != bool(args.snapshot):
        parser.error("--geography-db and --snapshot are required together")
    create_site(geography_db=args.geography_db, snapshot=args.snapshot).run(
        host="127.0.0.1",
        port=args.port,
        debug=False,
    )


if __name__ == "__main__":
    main()
