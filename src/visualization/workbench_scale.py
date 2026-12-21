"""Read and display the two validated zero-residual S8 configurations."""

import csv
import io
import json
import math
from pathlib import Path
from urllib.parse import quote

SOURCE = (
    Path(__file__).resolve().parents[2] / "docs/evidence/mvp3_s8_agricultural/scale-comparison.json"
)


def read_scale(path=SOURCE):
    report = json.loads(path.read_bytes())
    cases = report["cases"]
    if (
        report["schema"] != "mvp3-s8-observed-pair-v1"
        or (report["mode"], report["policy"], report["horizon_months"]) != ("STO", "P0", 60)
        or [(r["case"], r["job"]) for r in cases]
        != [("h500/K4", "2316810"), ("h700/K1", "2343744")]
    ):
        raise ValueError("Unexpected S8 comparison pairs.")
    for case in cases:
        regions = case["installed_by_state"]
        if (
            case["scenario_count"] != 9
            or case["service_ratio"] != 1
            or not case["four_zero"]
            or case["physical_expected"]
            != dict.fromkeys(("domestic", "static", "reception", "shipping"), 0)
            or case["open_candidates"] < case["installed_candidates"]
            or sum(r["sites"] for r in regions) != case["installed_candidates"]
            or not math.isclose(sum(r["static_t"] for r in regions), case["candidate_static_t"])
        ):
            raise ValueError("S8 capacity or service evidence differs from the published totals.")
        case["economic_brl"] = math.fsum([case["investment_brl"], case["operations_brl"]])
    return cases


def state_capacity_figure(cases, tr, locale):
    import plotly.graph_objects as go

    grouped = [{r["state"]: r for r in row["installed_by_state"]} for row in cases]
    states = sorted(
        grouped[0].keys() | grouped[1].keys(),
        key=lambda state: sum(r.get(state, {}).get("static_t", 0) for r in grouped),
    )
    figure = go.Figure()
    for case, counts, color in zip(cases, grouped, ("#276b98", "#216451"), strict=True):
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
    left, right = cases = read_scale()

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

    fields = list(left)
    fields.remove("installed_by_state")
    fields.remove("physical_expected")
    residual_columns = {
        "domestic": "unmet_t",
        "static": "static_t_period",
        "reception": "reception_t",
        "shipping": "shipping_t",
    }
    export = io.StringIO()
    writer = csv.DictWriter(
        export, fieldnames=fields + list(residual_columns.values()), extrasaction="ignore"
    )
    writer.writeheader()
    writer.writerows(
        {
            **row,
            **{column: row["physical_expected"][key] for key, column in residual_columns.items()},
        }
        for row in cases
    )
    state_count = len({row["state"] for case in cases for row in case["installed_by_state"]})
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
            html.P(tr("O par compara duas redes STO/P0 da mesma janela de 60 meses.")),
            html.P("h500/K4 · h700/K1", className="aside"),
            html.Div(
                [
                    metric("Atendimento doméstico nos nove cenários", "100% · 100%"),
                    metric(
                        "Candidatos instalados",
                        f"{left['installed_candidates']} · {right['installed_candidates']}",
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
                ]
            ),
            html.P(
                tr(
                    "A falta doméstica e as três folgas de capacidade "
                    "ficaram dentro das tolerâncias nos dois casos."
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
                    "As duas redes diferem no cadastro, nos arcos selecionados e no teto de "
                    "investimento K. A comparação descreve os planos observados."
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
