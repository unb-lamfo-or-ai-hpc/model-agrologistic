"""Version S8 case populations and directed road-distance coverage in a local SQLite ledger."""

import argparse
import csv
import io
import json
import math
import re
import sqlite3
import zipfile
from collections import defaultdict
from contextlib import closing
from hashlib import file_digest, sha256
from itertools import product
from pathlib import Path

from openpyxl import load_workbook

BASE = "inputs/normalized-v2/"
MANIFEST_SHA = "4889bfee9928c86d91319edbbfca46c6be847f45898cae40f62f9b17c3861354"
HISTORICAL = (215, 300, 400, 500)
EXTENDED = (600, 700, 800, 900)
FAMILIES = {
    "OD": ("origin", "warehouse"),
    "DC": ("warehouse", "customer"),
    "DD": ("warehouse", "warehouse"),
}
FROZEN_FAMILY = {"OW": "OD", "WD": "DC", "WW": "DD"}
REFERENCE_DISTANCE_LAYER = "mvp3-v2-selected"
ARCHIVED_DISTANCE_LAYER = "mvp3-v020-archived-h500"
SCHEMA = """
PRAGMA user_version=1;
CREATE TABLE metadata (key TEXT PRIMARY KEY, value TEXT NOT NULL);
CREATE TABLE warehouse (
    id TEXT PRIMARY KEY, municipality TEXT, uf TEXT, latitude REAL, longitude REAL,
    status TEXT NOT NULL, static_t REAL, capacity_rank INTEGER UNIQUE
);
CREATE TABLE node (
    role TEXT, id TEXT, latitude REAL NOT NULL, longitude REAL NOT NULL,
    PRIMARY KEY(role, id)
) WITHOUT ROWID;
CREATE TABLE population (
    h INTEGER PRIMARY KEY, selection TEXT NOT NULL
);
CREATE TABLE member (
    h INTEGER REFERENCES population(h), warehouse TEXT REFERENCES warehouse(id), position INTEGER,
    PRIMARY KEY(h, warehouse), UNIQUE(h, position)
) WITHOUT ROWID;
CREATE TABLE model_case (
    h INTEGER REFERENCES population(h), mode TEXT, profile TEXT, k INTEGER,
    evidence_state TEXT NOT NULL, PRIMARY KEY(h, mode, profile, k)
) WITHOUT ROWID;
CREATE TABLE historical_arc (
    h INTEGER REFERENCES population(h), family TEXT, origin TEXT, destination TEXT,
    product TEXT, distance_km REAL NOT NULL, source TEXT NOT NULL,
    PRIMARY KEY(h,family,origin,destination,product)
) WITHOUT ROWID;
CREATE TABLE road_layer (
    id TEXT PRIMARY KEY, provenance TEXT NOT NULL, engine_version TEXT, graph_sha256 TEXT
);
CREATE TABLE road_distance (
    layer TEXT REFERENCES road_layer(id), family TEXT, origin TEXT, destination TEXT,
    distance_km REAL NOT NULL, duration_s REAL, source TEXT NOT NULL,
    PRIMARY KEY(layer,family,origin,destination)
) WITHOUT ROWID;
CREATE TABLE route_requirement (
    family TEXT, origin TEXT, destination TEXT, first_h INTEGER REFERENCES population(h),
    PRIMARY KEY(family,origin,destination)
) WITHOUT ROWID;
CREATE VIEW route_status AS
    SELECT r.*, d.distance_km, d.duration_s,
           coalesce(d.source, 'pending') AS historical_coverage
    FROM route_requirement r LEFT JOIN road_distance d
    ON d.layer='mvp3-v2-selected'
    AND (d.family,d.origin,d.destination)=(r.family,r.origin,r.destination);
"""


def check(ok, message):
    if not ok:
        raise ValueError(message)


def hash_file(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def load_frozen(path):
    with zipfile.ZipFile(path) as archive:
        manifest = archive.read(BASE + "manifest.json")
        check(sha256(manifest).hexdigest() == MANIFEST_SHA, "Unexpected frozen input manifest")
        hashes = json.loads(manifest)["files"]

        def verified(name):
            raw = archive.read(BASE + name)
            check(sha256(raw).hexdigest() == hashes[name], f"Input hash differs: {name}")
            return raw

        sets = defaultdict(list)
        for row in csv.DictReader(
            io.TextIOWrapper(io.BytesIO(verified("sets.csv")), encoding="utf8")
        ):
            if row["mode"] == "sto" and row["field"] in {"warehouses", "origins", "customers"}:
                sets[int(row["population"]), row["field"]].append(
                    (int(row["position"]), row["value"])
                )
        nodes = json.loads(verified("nodes.json"))["500:sto"]
        raw_routes = verified("arcs.csv")
    return (
        {key: [name for _, name in sorted(items)] for key, items in sets.items()},
        nodes,
        raw_routes,
    )


def read_registry(path, member500):
    book = load_workbook(path, read_only=True, data_only=True)
    with closing(book):
        rows = book["Registry"].values
        header = next(rows)
        fields = (
            "CDA",
            "Município",
            "UF",
            "Latitude",
            "Longitude",
            "Status",
            "Cap. Estática (t)",
            "Em_h500",
        )
        indices = [header.index(field) for field in fields]
        registry = [tuple(row[i] for i in indices) for row in rows if row[0]]
    check(len({r[0] for r in registry}) == len(registry), "Duplicate CDA")
    check({r[0] for r in registry if r[-1] == 1} == set(member500), "h500 membership differs")
    check(sum(r[5] == "Existente" for r in registry) == 146, "Unexpected existing population")
    candidates = [
        r
        for r in registry
        if r[5] == "Candidato"
        and r[0] not in member500
        and isinstance(r[6], (float, int))
        and math.isfinite(r[6])
        and r[6] > 0
        and isinstance(r[3], (float, int))
        and -34 <= r[3] <= 6
        and isinstance(r[4], (float, int))
        and -75 <= r[4] <= -31
    ]
    candidates.sort(key=lambda r: (-r[6], r[0]))
    check(len(candidates) >= 400, "Insufficient additional eligible candidates")
    return registry, candidates[:400]


def historical_rows(raw):
    for r in csv.DictReader(io.TextIOWrapper(io.BytesIO(raw), encoding="utf8")):
        if r["arc_active"] == "1" and r["arc_family"] in FROZEN_FAMILY:
            distance = float(r["osrm_distance_km"])
            check(math.isfinite(distance) and distance >= 0, "Invalid frozen road distance")
            yield (
                int(r["population"]),
                FROZEN_FAMILY[r["arc_family"]],
                r["origin_id"],
                r["destination_id"],
                r["product"],
                distance,
                r["distance_status"],
            )


def road_universe(members, origins, customers):
    first_h = {w: max(600, min(h for h in EXTENDED if w in members[h])) for w in members[900]}
    for family, first, second in (
        ("OD", origins, members[900]),
        ("DC", members[900], customers),
        ("DD", members[900], members[900]),
    ):
        for start, finish in product(first, second):
            if family != "DD" or start != finish:
                a = first_h[start] if family != "OD" else 600
                b = first_h[finish] if family != "DC" else 600
                yield family, start, finish, max(a, b)


def coverage(db, layer):
    rows = db.execute(
        """
        SELECT h,r.family,count(*),count(d.distance_km)
        FROM population p JOIN route_requirement r ON r.first_h<=p.h
        LEFT JOIN road_distance d ON d.layer=? AND
            (d.family,d.origin,d.destination)=(r.family,r.origin,r.destination)
        GROUP BY h,r.family ORDER BY h,r.family
    """,
        (layer,),
    )
    return [
        dict(h=h, family=family, required=total, available=known, missing=total - known)
        for h, family, total, known in rows
    ]


def create_database(args):
    sets, nodes, routes = load_frozen(args.bundle)
    members = {h: sets[h, "warehouses"] for h in HISTORICAL}
    origins, customers = sets[500, "origins"], sets[500, "customers"]
    registry, rank = read_registry(args.registry, members[500])
    by_id = {r[0]: r for r in registry}
    ranks = {r[0]: i for i, r in enumerate(rank, 1)}
    for h in EXTENDED:
        members[h] = members[500] + [r[0] for r in rank[: h - 500]]
    for h, items in members.items():
        check(len(set(items)) == h, f"Membership count differs: h{h}")
    local_nodes = [
        (kind, key, nodes[key]["latitude"], nodes[key]["longitude"])
        for kind, group in (("origin", origins), ("customer", customers))
        for key in group
    ]
    local_nodes.extend(("warehouse", key, by_id[key][3], by_id[key][4]) for key in members[900])
    args.output.touch(exist_ok=False)
    with closing(sqlite3.connect(args.output)) as db, db:
        db.execute("PRAGMA foreign_keys=ON")
        db.executescript(SCHEMA)
        db.executemany(
            "INSERT INTO metadata VALUES (?,?)",
            [
                ("registry_sha256", hash_file(args.registry)),
                ("normalized_manifest_sha256", MANIFEST_SHA),
                ("protocol", "S8C-v1"),
                ("network", "W"),
                ("alpha", "disabled"),
                ("beta", "disabled"),
            ],
        )
        db.executemany(
            "INSERT INTO warehouse VALUES (?,?,?,?,?,?,?,?)",
            [(*r[:-1], ranks.get(r[0])) for r in registry],
        )
        db.executemany("INSERT INTO node VALUES (?,?,?,?)", local_nodes)
        for h, items in members.items():
            db.execute(
                "INSERT INTO population VALUES (?,?)",
                (h, "frozen" if h in HISTORICAL else "h500_plus_capacity_rank"),
            )
            db.executemany(
                "INSERT INTO member VALUES (?,?,?)", ((h, key, i) for i, key in enumerate(items, 1))
            )
            state = "validated" if h == 215 else "input_qualified" if h == 500 else "planned"
            if h in EXTENDED:
                state = "roads_pending"
            db.execute("INSERT INTO model_case VALUES (?,?,?,?,?)", (h, "STO", "P0", 1, state))
            if h in HISTORICAL:
                db.execute(
                    "INSERT INTO model_case VALUES (?,?,?,?,?)", (h, "STO", "P0", 4, "validated")
                )
        db.execute(
            "INSERT INTO road_layer VALUES (?,?,NULL,NULL)",
            (REFERENCE_DISTANCE_LAYER, "Frozen selected arcs from normalized v2"),
        )
        db.executemany("INSERT INTO historical_arc VALUES (?,?,?,?,?,?,?)", historical_rows(routes))
        check(
            db.execute("""SELECT 1 FROM historical_arc GROUP BY family,origin,destination
            HAVING min(distance_km)<>max(distance_km) OR min(source)<>max(source)
            LIMIT 1""").fetchone()
            is None,
            "Historical directed pair inconsistent across products or populations",
        )
        db.execute(
            """INSERT INTO road_distance
            SELECT ?,family,origin,destination,distance_km,NULL,source
            FROM historical_arc GROUP BY family,origin,destination""",
            (REFERENCE_DISTANCE_LAYER,),
        )
        db.executemany(
            "INSERT INTO route_requirement VALUES (?,?,?,?)",
            road_universe(members, origins, customers),
        )
        check(
            db.execute("PRAGMA integrity_check").fetchone()[0] == "ok", "SQLite integrity failure"
        )
        check(db.execute("PRAGMA foreign_key_check").fetchone() is None, "Foreign key failure")
        summary = {
            "protocol": "S8C-v1",
            "registry_sha256": hash_file(args.registry),
            "normalized_manifest_sha256": MANIFEST_SHA,
            "historical_product_arcs": db.execute("SELECT count(*) FROM historical_arc").fetchone()[
                0
            ],
            "historical_directed_pairs": db.execute(
                "SELECT count(*) FROM road_distance"
            ).fetchone()[0],
            "coverage": coverage(db, REFERENCE_DISTANCE_LAYER),
            "populations": [],
        }
        for h, items in members.items():
            extra = rank[: max(0, h - 500)]
            summary["populations"].append(
                dict(
                    h=h,
                    existing=146,
                    candidates=h - 146,
                    added_static_t=math.fsum(r[6] for r in extra),
                    added_min_static_t=min((r[6] for r in extra), default=None),
                    candidates_registry_static_t=math.fsum(
                        float(by_id[w][6]) for w in items if by_id[w][5] == "Candidato"
                    ),
                )
            )
    return summary


def insert_routes(args):
    """Ingest a separately measured road matrix without replacing frozen rows."""
    check(
        args.layer not in {REFERENCE_DISTANCE_LAYER, ARCHIVED_DISTANCE_LAYER},
        "Choose a new source layer",
    )
    check(args.layer.strip() and args.engine_version.strip(), "Layer and engine version required")
    check(re.fullmatch(r"[0-9a-f]{64}", args.graph_sha256), "Require a road-graph SHA-256")
    provenance = {
        "method": "OSRM Table driving",
        "first_csv_sha256": hash_file(args.csv),
        "dataset_id": args.dataset_id,
    }
    source = (args.layer, json.dumps(provenance), args.engine_version, args.graph_sha256)
    with closing(sqlite3.connect(args.database.as_uri() + "?mode=rw", uri=True)) as db, db:
        db.execute("PRAGMA foreign_keys=ON")
        exists = db.execute("SELECT * FROM road_layer WHERE id=?", (args.layer,)).fetchone()
        if exists:
            check(
                exists[2:] == source[2:], "Layer belongs to a different road graph or OSRM version"
            )
            if args.dataset_id:
                check(
                    exists[1].startswith("{")
                    and json.loads(exists[1]).get("dataset_id") == args.dataset_id,
                    "Layer belongs to a different OSRM dataset",
                )
        else:
            db.execute("INSERT INTO road_layer VALUES (?,?,?,?)", source)
        with args.csv.open(encoding="utf-8-sig", newline="") as stream:
            db.execute("CREATE TEMP TABLE batch AS SELECT * FROM road_distance WHERE 0")

            def records():
                for r in csv.DictReader(stream):
                    metres = float(r["distance_m"])
                    duration = float(r["duration_s"]) if r["duration_s"] else None
                    check(math.isfinite(metres) and metres >= 0, "Invalid distance")
                    check(
                        duration is None or math.isfinite(duration) and duration >= 0,
                        "Invalid duration",
                    )
                    check(r["source"] == "osrm", "Only OSRM measurements allowed in this layer")
                    yield (
                        args.layer,
                        r["family"],
                        r["origin"],
                        r["destination"],
                        metres / 1000,
                        duration,
                        r["source"],
                    )

            db.executemany("INSERT INTO batch VALUES (?,?,?,?,?,?,?)", records())
            check(
                db.execute("""SELECT 1 FROM batch b LEFT JOIN route_requirement r
                USING(family,origin,destination) WHERE r.family IS NULL LIMIT 1""").fetchone()
                is None,
                "Batch contains a pair outside the S8 route set",
            )
            check(
                db.execute("""SELECT 1 FROM batch GROUP BY family,origin,destination
                HAVING count(*)>1 LIMIT 1""").fetchone()
                is None,
                "Duplicate route within batch",
            )
            check(
                db.execute("""SELECT 1 FROM batch b JOIN road_distance d
                USING(layer,family,origin,destination)
                WHERE b.distance_km IS NOT d.distance_km OR b.duration_s IS NOT d.duration_s
                LIMIT 1""").fetchone()
                is None,
                "Conflicting measurement in same road layer",
            )
            db.execute("INSERT OR IGNORE INTO road_distance SELECT * FROM batch")
        return coverage(db, args.layer)


def export_incremental_matrix(args):
    """Export the complete directed matrix once the historical and new pairs reconcile."""
    with closing(sqlite3.connect(args.database.as_uri() + "?mode=ro", uri=True)) as db:
        archived = db.execute(
            "SELECT provenance,engine_version FROM road_layer WHERE id=?",
            (ARCHIVED_DISTANCE_LAYER,),
        ).fetchone()
        measured = db.execute(
            "SELECT provenance,engine_version,graph_sha256 FROM road_layer WHERE id=?",
            (args.layer,),
        ).fetchone()
        check(
            archived and measured and measured[0].startswith("{"),
            "Expected the archived layer and a new provenance-bound OSRM layer",
        )
        check(
            json.loads(measured[0]).get("dataset_id") == archived[0]
            and measured[1] == archived[1]
            and re.fullmatch(r"[0-9a-f]{64}", measured[2] or ""),
            "Archive and extension require the same OSRM dataset and engine",
        )
        joins = """
            FROM route_requirement r
            LEFT JOIN road_distance a
            ON a.layer=? AND (a.family,a.origin,a.destination)=(r.family,r.origin,r.destination)
            LEFT JOIN road_distance n
            ON n.layer=? AND (n.family,n.origin,n.destination)=(r.family,r.origin,r.destination)
            WHERE r.first_h<=?
        """
        params = (ARCHIVED_DISTANCE_LAYER, args.layer, args.h)
        counts = db.execute(
            """SELECT r.family,count(*),count(a.distance_km),count(n.distance_km),
                count(CASE WHEN a.distance_km IS NOT NULL AND n.distance_km IS NOT NULL THEN 1 END),
                count(CASE WHEN a.distance_km IS NULL AND n.distance_km IS NULL THEN 1 END)
            """
            + joins
            + " GROUP BY r.family ORDER BY r.family",
            params,
        ).fetchall()
        report = {
            family: dict(
                required=required, historic=historic, new=new, overlap=overlap, missing=missing
            )
            for family, required, historic, new, overlap, missing in counts
        }
        check(
            set(report) == set(FAMILIES)
            and all(v["overlap"] == v["missing"] == 0 for v in report.values()),
            f"Matrix unavailable for complete incremental export: {report}",
        )
        rows = db.execute(
            """SELECT r.family,r.origin,r.destination,coalesce(a.distance_km,n.distance_km),
                CASE WHEN a.distance_km IS NOT NULL THEN a.duration_s ELSE n.duration_s END,
                coalesce(a.layer,n.layer)
            """
            + joins
            + " ORDER BY r.family,r.origin,r.destination",
            params,
        )
        with args.output.open("x", encoding="utf-8", newline="") as stream:
            writer = csv.writer(stream)
            writer.writerow(
                ["family", "origin", "destination", "distance_km", "duration_s", "layer"]
            )
            writer.writerows(rows)
        return {
            "h": args.h,
            "coverage": report,
            "dataset_id": archived[0],
            "graph_sha256": measured[2],
            "csv_sha256": hash_file(args.output),
        }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_subparsers(dest="command", required=True)
    create = action.add_parser("build")
    for arg in ("registry", "bundle", "output", "receipt"):
        create.add_argument(arg, type=Path)
    route = action.add_parser("import-osrm")
    route.add_argument("database", type=lambda p: Path(p).resolve())
    route.add_argument("csv", type=Path)
    route.add_argument("--layer", required=True)
    route.add_argument("--graph-sha256", required=True)
    route.add_argument("--engine-version", required=True)
    route.add_argument("--dataset-id", help="Attach the immutable OSRM identity to this layer")
    export = action.add_parser("export-incremental")
    export.add_argument("database", type=lambda p: Path(p).resolve())
    export.add_argument("output", type=Path)
    export.add_argument("--h", required=True, type=int, choices=EXTENDED)
    export.add_argument("--layer", required=True)
    args = parser.parse_args()
    if args.command == "build":
        summary = create_database(args)
        with args.receipt.open("x", encoding="utf-8") as stream:
            json.dump(summary, stream, indent=2)
    elif args.command == "import-osrm":
        print(json.dumps(insert_routes(args), indent=2))
    else:
        print(json.dumps(export_incremental_matrix(args), indent=2))


if __name__ == "__main__":
    main()
