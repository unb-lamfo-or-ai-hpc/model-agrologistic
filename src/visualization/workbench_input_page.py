"""Run a trilingual, workstation-local Dash page for S9-B input drafts."""

from __future__ import annotations

import argparse
import base64
import csv
import hashlib
import io
import json
import sqlite3
from contextlib import closing
from functools import lru_cache
from pathlib import Path
from uuid import uuid4

from src.logic.effective_baseline import load_bundle
from src.visualization.workbench import number
from src.visualization.workbench_inputs import COLUMNS, FIELDS, prepare_draft

LANGUAGES = {
    "en": ("English", "/"),
    "pt-br": ("Português", "/pt-br/"),
    "es": ("Español", "/es/"),
}
TEXT = {
    "en": (
        "Input drafts",
        "Supply and demand",
        "Warehouses",
        "Reference population",
        "Model",
        "CSV edits",
        "Review",
        "Save draft",
        "Saved",
        "Check the input",
        "Scenario",
        "Supply (t)",
        "Domestic demand (t)",
        "Export upper bound (t)",
        "Supply minus domestic demand (t)",
        "Use the frozen membership or enter one CDA per line to review a custom set.",
        "Existing",
        "Candidates",
        "Custom CDAs",
        "Changes",
        "Draft identity",
        "Use t/period in the unit column. Each key identifies an existing monthly record.",
        "Review a draft before saving it.",
        "Existing membership",
    ),
    "pt-br": (
        "Rascunhos de entrada",
        "Oferta e demanda",
        "Armazéns",
        "População de referência",
        "Modelo",
        "Edições CSV",
        "Validar",
        "Salvar rascunho",
        "Salvo",
        "Confira a entrada",
        "Cenário",
        "Oferta (t)",
        "Demanda doméstica (t)",
        "Teto de exportação (t)",
        "Oferta menos demanda doméstica (t)",
        "Use o conjunto congelado ou informe um CDA por linha para conferir uma seleção própria.",
        "Existentes",
        "Candidatos",
        "CDAs da seleção",
        "Alterações",
        "Identidade do rascunho",
        "Use t/period na coluna de unidade. Cada chave identifica um registro mensal existente.",
        "Valide o rascunho antes de salvar.",
        "Composição da rede",
    ),
    "es": (
        "Borradores de entrada",
        "Oferta y demanda",
        "Almacenes",
        "Población de referencia",
        "Modelo",
        "Cambios en CSV",
        "Validar",
        "Guardar borrador",
        "Guardado",
        "Revise la entrada",
        "Escenario",
        "Oferta (t)",
        "Demanda interna (t)",
        "Límite de exportación (t)",
        "Oferta menos demanda interna (t)",
        "Use el conjunto de referencia o indique un CDA por línea para revisar un conjunto propio.",
        "Existentes",
        "Candidatos",
        "CDA de la selección",
        "Cambios",
        "Identidad del borrador",
        "Use t/period en la columna de unidad. Cada clave identifica un registro mensual.",
        "Valide el borrador antes de guardarlo.",
        "Composición de la red",
    ),
}
LABELS = (
    "title",
    "quantity",
    "warehouse",
    "population",
    "mode",
    "csv",
    "review",
    "save",
    "saved",
    "error",
    "scenario",
    "supply",
    "domestic",
    "export",
    "balance",
    "membership_hint",
    "existing",
    "candidate",
    "custom",
    "changes",
    "identity",
    "csv_hint",
    "needs_review",
    "known_membership",
)


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def warehouse_draft(database, population, custom):
    with closing(sqlite3.connect(database.resolve().as_uri() + "?mode=ro", uri=True)) as db:
        frozen = db.execute(
            "SELECT warehouse FROM member WHERE h=? ORDER BY position", (population,)
        ).fetchall()
        if not frozen:
            raise ValueError("Unknown reference population.")
        membership = [s.strip() for s in (custom or "").splitlines() if s.strip()]
        membership = membership or [row[0] for row in frozen]
        if len(membership) != len(set(membership)):
            raise ValueError("Repeated CDA.")
        registry = {
            name: (status, static, lat, lon)
            for name, status, static, lat, lon in db.execute(
                "SELECT id,status,static_t,latitude,longitude FROM warehouse"
            )
        }
    counts = {"existing": 0, "candidate": 0}
    for name in membership:
        status, capacity, lat, lon = registry.get(name, (None, None, None, None))
        role = {"Existente": "existing", "Candidato": "candidate"}.get(status)
        if (
            role is None
            or capacity is None
            or not 0 < capacity < float("inf")
            or lat is None
            or lon is None
            or not -90 <= lat <= 90
            or not -180 <= lon <= 180
        ):
            raise ValueError(f"CDA with missing or invalid registry entry: {name}")
        counts[role] += 1
    return {
        "schema": "agrologistic-warehouse-draft-v1",
        "reference_population": population,
        "warehouse_ids": membership,
        "role_counts": counts,
        "warehouse_sqlite_sha256": digest(database),
        "solver_admission": False,
    }


def create_site(bundle, draft_dir, warehouse_db=None):
    from dash import Dash, Input, Output, State, ctx, dcc, html
    from flask import Flask

    bundle = Path(bundle).resolve()
    draft_dir = Path(draft_dir).resolve()
    if draft_dir.is_relative_to(bundle):
        raise ValueError("Save drafts outside the reference bundle.")
    warehouse_db = Path(warehouse_db).resolve() if warehouse_db else None
    manifest_path = bundle / "manifest.json"
    manifest_hash = digest(manifest_path)
    scopes = json.loads(manifest_path.read_text(encoding="utf-8"))["cases"]
    populations = sorted({int(scope.split(":")[0]) for scope in scopes})
    warehouse_populations = []
    if warehouse_db:
        with closing(sqlite3.connect(warehouse_db.as_uri() + "?mode=ro", uri=True)) as db:
            warehouse_populations = [
                h for (h,) in db.execute("SELECT h FROM population ORDER BY h")
            ]
    server = Flask(__name__)

    @lru_cache(maxsize=4)
    def reference(population, mode):
        if digest(manifest_path) != manifest_hash:
            raise ValueError("Reference manifest changed. Restart with the intended bundle.")
        if f"{population}:{mode}" not in scopes:
            raise ValueError("This reference does not contain the selected model.")
        data, config = load_bundle(bundle, population, mode)
        if digest(manifest_path) != manifest_hash:
            raise ValueError("Reference manifest changed during validation.")
        return data, config

    def register(locale, path):
        t = dict(zip(LABELS, TEXT[locale], strict=True))
        app = Dash(__name__, server=server, url_base_pathname=path, title=t["title"])
        app.index_string = app.index_string.replace("<html>", f'<html lang="{locale}">', 1)
        csv_actions = {
            "en": ("Open CSV", "Download reference CSV"),
            "pt-br": ("Abrir CSV", "Baixar CSV de referência"),
            "es": ("Abrir CSV", "Descargar CSV de referencia"),
        }
        open_csv, export_csv = csv_actions[locale]
        controls = [
            html.Label(
                [
                    t["population"],
                    dcc.Dropdown(
                        populations,
                        populations[0],
                        clearable=False,
                        id="population",
                    ),
                ]
            ),
            html.Label(
                [
                    t["mode"],
                    dcc.Dropdown(
                        ["det", "sto"],
                        "det" if f"{populations[0]}:det" in scopes else "sto",
                        clearable=False,
                        id="mode",
                    ),
                ]
            ),
            html.Label(
                [
                    t["csv"],
                    dcc.Textarea(
                        id="edits",
                        value=",".join(COLUMNS) + "\n",
                        style={"width": "100%", "height": 160},
                    ),
                ],
            ),
            html.P(t["csv_hint"]),
            dcc.Upload(html.Button(open_csv), id="quantity-upload", accept=".csv", multiple=False),
            html.Button(export_csv, id="quantity-template"),
            dcc.Download(id="quantity-download"),
            html.Div(id="quantity-csv-message", role="status"),
            html.Button(t["review"], id="review"),
            html.Button(t["save"], id="save", disabled=True),
            html.Div(id="quantity-result", role="status"),
            dcc.Store(id="quantity-review"),
        ]
        tabs = [dcc.Tab(controls, label=t["quantity"])]
        if warehouse_populations:
            tabs.append(
                dcc.Tab(
                    [
                        html.P(t["membership_hint"]),
                        html.Label(
                            [
                                t["known_membership"],
                                dcc.Dropdown(
                                    warehouse_populations,
                                    warehouse_populations[0],
                                    id="warehouse-pop",
                                    clearable=False,
                                ),
                            ]
                        ),
                        html.Label(
                            [
                                t["custom"],
                                dcc.Textarea(
                                    id="warehouse-list",
                                    style={"width": "100%", "height": 160},
                                ),
                            ]
                        ),
                        html.Button(t["review"], id="warehouse-review"),
                        html.Button(t["save"], id="warehouse-save", disabled=True),
                        html.Div(id="warehouse-result", role="status"),
                        dcc.Store(id="warehouse-review-receipt"),
                    ],
                    label=t["warehouse"],
                )
            )
        app.layout = html.Main(
            [
                html.Nav(
                    [
                        html.A(label, href=url, lang=code, style={"marginRight": 18})
                        for code, (label, url) in LANGUAGES.items()
                    ]
                ),
                html.H1(t["title"]),
                dcc.Tabs(tabs),
            ],
            style={
                "maxWidth": "64rem",
                "margin": "2rem auto",
                "padding": "0 1rem",
                "fontFamily": "system-ui, sans-serif",
            },
        )

        def review_digest(draft):
            return hashlib.sha256(
                json.dumps(draft, sort_keys=True, allow_nan=False).encode("utf-8")
            ).hexdigest()

        def persist(draft, verified, kind):
            observed = review_digest(draft)
            if ctx.triggered_id == ("save" if kind == "quantities" else "warehouse-save"):
                if verified != observed:
                    raise ValueError(t["needs_review"])
                draft_dir.mkdir(parents=True, exist_ok=True)
                destination = draft_dir / f"{kind}-{uuid4().hex}.json"
                with destination.open("x", encoding="utf-8") as stream:
                    json.dump(draft, stream, ensure_ascii=False, indent=2, allow_nan=False)
                    stream.write("\n")
                return html.P(f"{t['saved']} · {destination.name}"), observed
            return None, observed

        @app.callback(
            Output("edits", "value"),
            Output("quantity-csv-message", "children"),
            Input("quantity-upload", "contents"),
            prevent_initial_call=True,
        )
        def uploaded_csv(contents):
            from dash import no_update

            try:
                raw = base64.b64decode(contents.split(",", 1)[1], validate=True)
                return raw.decode("utf-8-sig"), None
            except (AttributeError, IndexError, ValueError):
                return no_update, f"{t['error']} · CSV (UTF-8)"

        @app.callback(
            Output("quantity-download", "data"),
            Input("quantity-template", "n_clicks"),
            State("population", "value"),
            State("mode", "value"),
            prevent_initial_call=True,
        )
        def reference_csv(_, population, mode):
            from dash.exceptions import PreventUpdate

            try:
                data, _ = reference(population, mode)
            except (KeyError, ValueError, OSError):
                raise PreventUpdate from None
            buffer = io.StringIO(newline="")
            writer = csv.writer(buffer)
            writer.writerow(COLUMNS)
            suffix = "_s" if mode == "sto" else ""
            for name in FIELDS:
                field = name + suffix
                writer.writerows(
                    (field, json.dumps(key, ensure_ascii=False), "t/period", value)
                    for key, value in getattr(data, field).items()
                )
            return dcc.send_string(buffer.getvalue(), f"quantities-h{population}-{mode}.csv")

        @app.callback(
            Output("quantity-result", "children"),
            Output("save", "disabled"),
            Output("quantity-review", "data"),
            Input("review", "n_clicks"),
            Input("save", "n_clicks"),
            Input("population", "value"),
            Input("mode", "value"),
            Input("edits", "value"),
            State("quantity-review", "data"),
            prevent_initial_call=True,
        )
        def quantities(_review, _save, population, mode, edits, verified):
            if ctx.triggered_id not in {"review", "save"}:
                return None, True, None
            try:
                data, config = reference(population, mode)
                draft = prepare_draft(data, config, edits or "")
                draft.update(population=population, bundle_manifest_sha256=manifest_hash)
                saved, observed = persist(draft, verified, "quantities")
            except (ValueError, OSError, KeyError) as error:
                return f"{t['error']} · {error}", True, None
            keys = (
                "scenario",
                "supply_t",
                "domestic_demand_t",
                "export_demand_t",
                "supply_minus_domestic_demand_t",
            )
            return (
                [
                    saved,
                    html.P(f"{t['changes']} · {len(draft['changes'])}"),
                    html.P(
                        [t["identity"], " · ", html.Code(draft["draft_effective_input_sha256"])]
                    ),
                    html.Table(
                        [
                            html.Thead(
                                html.Tr(
                                    [
                                        html.Th(t[k])
                                        for k in (
                                            "scenario",
                                            "supply",
                                            "domestic",
                                            "export",
                                            "balance",
                                        )
                                    ]
                                )
                            ),
                            html.Tbody(
                                [
                                    html.Tr(
                                        [
                                            html.Td(
                                                (row[k] or "DET")
                                                if k == "scenario"
                                                else number(row[k], 2, locale=locale)
                                            )
                                            for k in keys
                                        ]
                                    )
                                    for row in draft["quantity_totals"]
                                ]
                            ),
                        ]
                    ),
                ],
                False,
                observed,
            )

        if warehouse_populations:

            @app.callback(
                Output("warehouse-result", "children"),
                Output("warehouse-save", "disabled"),
                Output("warehouse-review-receipt", "data"),
                Input("warehouse-review", "n_clicks"),
                Input("warehouse-save", "n_clicks"),
                Input("warehouse-pop", "value"),
                Input("warehouse-list", "value"),
                State("warehouse-review-receipt", "data"),
                prevent_initial_call=True,
            )
            def warehouses(_review, _save, population, custom, verified):
                if ctx.triggered_id not in {"warehouse-review", "warehouse-save"}:
                    return None, True, None
                try:
                    draft = warehouse_draft(warehouse_db, population, custom)
                    saved, observed = persist(draft, verified, "warehouses")
                    counts = draft["role_counts"]
                except (ValueError, OSError, sqlite3.Error) as error:
                    return f"{t['error']} · {error}", True, None
                return (
                    [
                        saved,
                        html.P(f"{t['existing']} · {counts['existing']}"),
                        html.P(f"{t['candidate']} · {counts['candidate']}"),
                        html.P([t["identity"], " · ", html.Code(observed)]),
                    ],
                    False,
                    observed,
                )

        return app

    apps = {locale: register(locale, path) for locale, (_, path) in LANGUAGES.items()}
    return apps["en"]


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bundle", type=Path, required=True)
    parser.add_argument("--draft-dir", type=Path, required=True)
    parser.add_argument("--warehouse-db", type=Path)
    parser.add_argument("--port", type=int, default=8063)
    args = parser.parse_args(argv)
    create_site(args.bundle, args.draft_dir, args.warehouse_db).run(
        host="127.0.0.1", port=args.port, debug=False
    )


if __name__ == "__main__":
    main()
