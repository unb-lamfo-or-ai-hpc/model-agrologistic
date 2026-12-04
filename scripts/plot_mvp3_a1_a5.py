"""Observed scientific exhibits with explicit coordinate envelopes; no fitted frontier."""

import json
from pathlib import Path

import plotly.graph_objects as go
from plotly.subplots import make_subplots

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "docs/evidence/mvp3_a1_a5_20261203"
OUTPUT = ROOT / "output/mvp3-a1-a5-20261203"


def main():
    OUTPUT.mkdir(exist_ok=True)
    rows = json.loads((SOURCE / "summary.json").read_bytes())["coordinates"]
    fig = make_subplots(rows=1, cols=2, subplot_titles=["DET", "STO"])
    for col, mode in enumerate(("det", "sto"), 1):
        data = [r for r in rows if r["mode"] == mode]
        fig.add_trace(
            go.Scatter(
                x=[r["economic_cost_BRL"] / 1e9 for r in data],
                y=[100 * r["aggregate_service_ratio"] for r in data],
                error_x={
                    "type": "data",
                    "symmetric": False,
                    "array": [(r["economic_upper"] - r["economic_cost_BRL"]) / 1e9 for r in data],
                    "arrayminus": [
                        (r["economic_cost_BRL"] - r["economic_lower"]) / 1e9 for r in data
                    ],
                },
                error_y={
                    "type": "data",
                    "symmetric": False,
                    "array": [
                        100 * (r["service_upper"] - r["aggregate_service_ratio"]) for r in data
                    ],
                    "arrayminus": [
                        100 * (r["aggregate_service_ratio"] - r["service_lower"]) for r in data
                    ],
                },
                mode="markers+text",
                text=[r["case"].split("/", 1)[1] for r in data],
                textposition="top center",
                textfont={"size": 10},
                customdata=[
                    [
                        r["case"],
                        r["capacity_penalty_BRL"] / 1e9,
                        100 * r["minimum_product_scenario_service_ratio"],
                    ]
                    for r in data
                ],
                marker={
                    "size": 12,
                    "color": [r["capacity_penalty_BRL"] / 1e9 for r in data],
                    "coloraxis": "coloraxis",
                    "line": {"width": 1, "color": "#162b3b"},
                },
                hovertemplate=(
                    "%{customdata[0]}<br>Coste económico %{x:.6f} mil millones BRL"
                    "<br>Servicio %{y:.8f}%<br>Penalidad capacidad "
                    "%{customdata[1]:.6f} mil millones BRL<br>Mínimo "
                    "producto/escenario %{customdata[2]:.8f}%<extra></extra>"
                ),
                showlegend=False,
            ),
            row=1,
            col=col,
        )
        fig.update_xaxes(title_text="Coste económico (10⁹ BRL), minimizar", row=1, col=col)
        fig.update_yaxes(
            title_text="Servicio agregado (%), maximizar", range=[89, 101.2], row=1, col=col
        )
    fig.update_layout(
        title="Menú observado: 16 vectores únicos; intervalos de reconstrucción numérica",
        coloraxis={
            "colorscale": "Cividis",
            "colorbar": {"title": "Penalidad<br>capacidad<br>(10⁹ BRL)"},
        },
        template="plotly_white",
        width=1250,
        height=650,
        margin={"b": 115},
    )
    fig.add_annotation(
        x=0.5,
        y=-0.2,
        xref="paper",
        yref="paper",
        showarrow=False,
        text="K original conservado. Políticas distintas: comprobar admisibilidad. "
        "No es una frontera global; no se interpolan puntos.",
    )
    fig.write_html(OUTPUT / "coste_servicio_capacidad_ES.html", include_plotlyjs=True)
    (SOURCE / "coste_servicio_capacidad_ES.plotly.json").write_text(fig.to_json(), encoding="utf-8")
    # All three coordinates are minimized after the explicit service complement.
    par = go.Figure()
    for mode in ("det", "sto"):
        data = [r for r in rows if r["mode"] == mode]
        par.add_trace(
            go.Parcoords(
                name=mode.upper(),
                visible=(mode == "det"),
                line={
                    "color": list(range(len(data))),
                    "colorscale": "Cividis",
                    "showscale": True,
                    "colorbar": {"title": "Índice del vector"},
                },
                dimensions=[
                    {
                        "label": "Vector",
                        "values": list(range(len(data))),
                        "tickvals": list(range(len(data))),
                        "ticktext": [r["case"].split("/", 1)[1] for r in data],
                    },
                    {
                        "label": "Coste económico (10⁹ BRL) ↓",
                        "values": [r["economic_cost_BRL"] / 1e9 for r in data],
                    },
                    {
                        "label": "Falta relativa agregada (%) ↓",
                        "values": [100 * (1 - r["aggregate_service_ratio"]) for r in data],
                    },
                    {
                        "label": "Penalidad capacidad (10⁹ BRL) ↓",
                        "values": [r["capacity_penalty_BRL"] / 1e9 for r in data],
                    },
                ],
            )
        )
    par.update_layout(
        template="plotly_white",
        width=1200,
        height=650,
        title="Coordenadas paralelas observadas — DET/STO separados",
        margin={"l": 150, "r": 150, "t": 125, "b": 70},
        updatemenus=[
            {
                "buttons": [
                    {"label": "DET", "method": "update", "args": [{"visible": [True, False]}]},
                    {"label": "STO", "method": "update", "args": [{"visible": [False, True]}]},
                ],
                "x": 0.5,
                "y": 1.2,
            }
        ],
    )
    par.write_html(OUTPUT / "coordenadas_paralelas_ES.html", include_plotlyjs=True)
    (SOURCE / "coordenadas_paralelas_ES.plotly.json").write_text(par.to_json(), encoding="utf-8")
    print(json.dumps({"output": str(OUTPUT), "observed_vectors": len(rows)}))


if __name__ == "__main__":
    main()
