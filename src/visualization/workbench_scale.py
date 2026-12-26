"""Compare validated S8 plans with their observed physical residuals."""

import csv
import io
import json
import math
from pathlib import Path
from urllib.parse import quote

SOURCE = (
    Path(__file__).resolve().parents[2] / "docs/evidence/mvp3_s9/scale-observations.json"
)
RESIDUALS = {
    "domestic": "unmet_t",
    "static": "static_t_period",
    "reception": "reception_t",
    "shipping": "shipping_t",
}


def read_scale(path=SOURCE):
    report = json.loads(path.read_bytes())
    cases = report["cases"]
    if (
        report["schema"] != "mvp3-s9-observed-scale-v1"
        or (report["mode"], report["policy"], report["horizon_months"]) != ("STO", "P0", 60)
        or [(r["case"], r["job"]) for r in cases]
        != [("h500/K4", "2316810"), ("h600/K1", "2346064"), ("h700/K1", "2343744")]
    ):
        raise ValueError("Unexpected S8 comparison pairs.")
    for case, meets_tolerances in zip(cases, (True, False, True), strict=True):
        regions = case["installed_by_state"]
        residuals = case["physical_expected"]
        service = case["service_ratio"]
        if (
            case["scenario_count"] != 9
            or case["four_zero"] is not meets_tolerances
            or not 0 <= service <= 1
            or (service == 1) != meets_tolerances
            or residuals.keys() != RESIDUALS.keys()
            or any(not math.isfinite(value) or value < 0 for value in residuals.values())
            or (meets_tolerances and any(residuals.values()))
            or (not meets_tolerances and min(residuals["domestic"], residuals["static"]) <= 0)
            or case["open_candidates"] < case["installed_candidates"]
            or len({row["state"] for row in regions}) != len(regions)
            or sum(r["sites"] for r in regions) != case["installed_candidates"]
            or not math.isclose(
                math.fsum(r["static_t"] for r in regions), case["candidate_static_t"]
            )
        ):
            raise ValueError("S8 capacity or service evidence differs from the published totals.")
        case["economic_brl"] = math.fsum([case["investment_brl"], case["operations_brl"]])
    return cases


def state_capacity_figure(cases, tr, locale):
    import plotly.graph_objects as go

    grouped = [{r["state"]: r for r in row["installed_by_state"]} for row in cases]
    states = sorted(
        set().union(*grouped),
        key=lambda state: (sum(r.get(state, {}).get("static_t", 0) for r in grouped), state),
    )
    figure = go.Figure()
    for case, counts, color in zip(cases, grouped, ("#276b98", "#a34b19", "#216451"), strict=True):
        figure.add_bar(
            x=[counts.get(state, {}).get("static_t", 0) / 1e6 for state in states],
            y=states,
            orientation="h",
            name=case["case"],
            marker_color=color,
            customdata=[counts.get(state, {}).get("sites", 0) for state in states],
            hovertemplate=(
                "%{y} · %{fullData.name}<br>%{x:.3f} Mt<br>"
                + tr("Candidatos instalados")
                + ": %{customdata}<extra></extra>"
            ),
        )
    figure.update_layout(
        template="simple_white",
        autosize=True,
        barmode="group",
        margin={"l": 50, "r": 22, "t": 54, "b": 48},
        font={"family": "Inter, Segoe UI, sans-serif", "color": "#213a34"},
        legend={"orientation": "h", "x": 0, "y": 1.02, "yanchor": "bottom"},
        xaxis_title=tr("Milhões de toneladas"),
        separators=".," if locale == "en" else ",.",
    )
    figure.update_xaxes(automargin=True, rangemode="tozero", gridcolor="#e9eeeb")
    figure.update_yaxes(automargin=True)
    return figure


def comparison_section(html, dcc, tr, fmt, locale):
    cases = read_scale()
    for case in cases:
        case.update({col: case["physical_expected"][key] for key, col in RESIDUALS.items()})

    def table(labelled_fields):
        return html.Div(
            html.Table(
                [
                    html.Thead(
                        html.Tr(
                            [
                                html.Th(tr("Indicador")),
                                *(html.Th(case["case"], scope="col") for case in cases),
                            ]
                        )
                    ),
                    html.Tbody(
                        [
                            html.Tr(
                                [
                                    html.Th(tr(label), scope="row"),
                                    *(html.Td(format_value(row[key])) for row in cases),
                                ]
                            )
                            for label, key, format_value in labelled_fields
                        ]
                    ),
                ],
                className="scale-table",
            ),
            className="scroll",
        )

    def money(value):
        return fmt(value / 1e9, 3)

    def metric(label, value):
        return html.Div([html.Span(tr(label)), html.Strong(value)], className="metric")

    fields = [key for key in cases[0] if key not in {"installed_by_state", "physical_expected"}]
    export = io.StringIO()
    writer = csv.DictWriter(
        export, fieldnames=fields, extrasaction="ignore"
    )
    writer.writeheader()
    writer.writerows(cases)
    state_count = len({row["state"] for case in cases for row in case["installed_by_state"]})
    service_labels = [
        f"{fmt(case['service_ratio'] * 100, 0 if case['four_zero'] else 6)}%" for case in cases
    ]
    return html.Section(
        [
            html.Div(
                [
                    html.H2(tr("Escala agrícola")),
                    html.A(
                        tr("Baixar CSV"),
                        className="download-link",
                        href="data:text/csv;charset=utf-8," + quote(export.getvalue(), safe=""),
                        download="mvp3-sto-p0-scale-comparison.csv",
                    ),
                ],
                className="section-heading",
            ),
            html.P(tr(
                "A comparação reúne três configurações STO/P0 ao longo dos mesmos 60 meses."
            )),
            html.P(" · ".join(case["case"] for case in cases), className="aside"),
            html.Div(
                [
                    metric("Atendimento doméstico agregado", " · ".join(service_labels)),
                    metric(
                        "Candidatos instalados",
                        " · ".join(str(case["installed_candidates"]) for case in cases),
                    ),
                    metric(
                        "Capacidade instalada em candidatos",
                        " · ".join(
                            f"{fmt(case['candidate_static_t'] / 1e6, 2)} Mt" for case in cases
                        ),
                    ),
                ],
                className="detail-grid",
            ),
            table(
                [
                    ("Indicadores de abertura", "open_candidates", str),
                    ("Investimento (R$ bi)", "investment_brl", money),
                    ("Custo operacional (R$ bi)", "operations_brl", money),
                    ("Custo econômico (R$ bi)", "economic_brl", money),
                    ("Gap final (%)", "gap_fraction", lambda value: fmt(value * 100, 6)),
                    ("Demanda doméstica não atendida esperada (t)", "unmet_t", lambda v: fmt(v, 2)),
                    ("Armazenagem emergencial esperada", "static_t_period",
                     lambda v: f"{fmt(v, 2)} {tr('t-período')}"),
                    ("Recepção emergencial esperada (t)", "reception_t", lambda v: fmt(v, 2)),
                    ("Expedição emergencial esperada (t)", "shipping_t", lambda v: fmt(v, 2)),
                    ("Cumpre as quatro tolerâncias físicas", "four_zero",
                     lambda v: tr("Sim") if v else tr("Não")),
                ]
            ),
            html.P(
                tr(
                    "h500/K4 e h700/K1 cumprem as quatro tolerâncias nos nove cenários. "
                    "h600/K1 mantém falta doméstica e armazenagem emergencial."
                ),
                className="aside",
            ),
            html.H3(tr("Capacidade estática instalada por UF")),
            dcc.Graph(
                figure=state_capacity_figure(cases, tr, locale),
                responsive=True,
                config={"displaylogo": False},
                style={"height": f"{max(320, 110 + 32 * state_count)}px"},
            ),
            html.P(
                tr(
                    "Mato Grosso concentra o maior aumento de capacidade "
                    "entre os planos comparados."
                ),
                className="aside",
            ),
            html.P(
                tr(
                    "O cadastro, os arcos selecionados e o teto de investimento K variam entre "
                    "as configurações. Os resultados descrevem os planos observados."
                )
            ),
            html.Details(
                [
                    html.Summary(tr("Recursos computacionais")),
                    table(
                        [
                            ("Tempo Slurm", "slurm_elapsed", str),
                            ("Construção (min)", "model_build_s", lambda value: fmt(value / 60, 2)),
                            (
                                "Otimização (min)",
                                "optimization_s",
                                lambda value: fmt(value / 60, 2),
                            ),
                            ("Validação (min)", "validation_s", lambda value: fmt(value / 60, 2)),
                            (
                                "Memória RSS do passo (GiB)",
                                "slurm_step_maxrss_kib",
                                lambda value: fmt(value / 2**20, 2),
                            ),
                            ("Threads na barreira", "barrier_threads", str),
                            ("Threads no final", "gurobi_threads", str),
                        ]
                    ),
                ]
            ),
        ],
        id="s9-scale",
        className="section scale-section",
    )
