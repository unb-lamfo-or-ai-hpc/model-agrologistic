"""Recover the archived full h500 OSRM matrix in a new S8 SQLite snapshot."""

from __future__ import annotations

import argparse
import io
import json
import math
import sqlite3
from collections import Counter
from contextlib import closing
from hashlib import file_digest, sha256
from pathlib import Path
from zipfile import ZipFile

from openpyxl import load_workbook

ARCHIVE_SHA = "583b04afb49c4cba13c9d0aaa18131e12a18bac1da410cd801616bd0b639811f"
ARCHIVED_MATRIX = "mvp3-v020-archived-h500"
SELECTED_MATRIX = "mvp3-v2-selected"
FAMILIES = {
    "OD": ("origin", "warehouse"),
    "DC": ("warehouse", "customer"),
    "DD": ("warehouse", "warehouse"),
}
COORD_TOLERANCE = 1e-10
DISTANCE_TOLERANCE_KM = 1e-9


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def load_archived_workbook(path, release):
    require(
        digest(path) == release["source_archive_sha256"] == ARCHIVE_SHA,
        "Source archive differs from the release record",
    )
    item = next(row for row in release["items"] if row["population"] == 500)
    with ZipFile(path) as z:
        workbook = z.read(item["workbook_member"])
        audit_blob = z.read(item["audit_member"])
    require(sha256(workbook).hexdigest() == item["workbook_sha256"], "Workbook SHA mismatch")
    require(sha256(audit_blob).hexdigest() == item["audit_sha256"], "Materialization SHA mismatch")
    audit = json.loads(audit_blob)
    require(audit["output_workbook_sha256"] == item["workbook_sha256"], "Audit workbook mismatch")
    provenance = audit["distance_provenance"]
    published_provenance = {key: value for key, value in provenance.items() if key != "endpoint"}
    require(published_provenance == item["distance_provenance"], "Routing provenance mismatch")
    require(
        provenance["profile"] == "driving" and provenance["fallback_count"] == 0,
        "Expected driving measurements without fallbacks",
    )
    return load_workbook(io.BytesIO(workbook), read_only=True, data_only=True), item


def tab(sheet, fields):
    rows = iter(sheet.values)
    headers = next(rows)
    positions = [headers.index(field) for field in fields]
    for row in rows:
        yield tuple(row[i] for i in positions)


def archive_coordinates(workbook):
    coordinates = {}
    for sheet, role, identifiers in (
        ("Oferta", "origin", ["Cidade"]),
        ("Demanda", "customer", ["Cidade", "Tipo_Demanda"]),
        ("Warehouses", "warehouse", ["CDA"]),
    ):
        rows = list(tab(workbook[sheet], [*identifiers, "Latitude", "Longitude"]))
        types = {}
        if role == "customer":
            for name, demand_type, *_ in rows:
                types.setdefault(name, set()).add(demand_type)
        for name, *values, latitude, longitude in rows:
            if len(types.get(name, ())) > 1:
                name = f"{name} | {values[0]}"
            point = (float(latitude), float(longitude))
            require(all(math.isfinite(v) for v in point), f"Invalid coordinate for {role}")
            key = (role, name)
            require(
                coordinates.setdefault(key, point) == point,
                f"Conflicting coordinates in archived inputs for {role}",
            )
    return coordinates


def match_coordinates(db, historical):
    expected = {
        (role, name): (lat, lon)
        for role, name, lat, lon in db.execute("""
            SELECT role,id,latitude,longitude FROM node
            WHERE role<>'warehouse' OR id IN (SELECT warehouse FROM member WHERE h=500)
        """)
    }
    require(expected.keys() == historical.keys(), "Archived and S8 node identifiers differ")
    mismatches = [
        (role, key)
        for (role, key), coordinate in expected.items()
        if any(
            abs(a - b) > COORD_TOLERANCE
            for a, b in zip(coordinate, historical[role, key], strict=True)
        )
    ]
    return set(mismatches)


def import_matrix(db, workbook, item, coordinate_mismatches):
    total, included = Counter(), Counter()
    provenance = item["distance_provenance"]["dataset_id"]
    db.execute("INSERT INTO road_layer VALUES (?,?,?,NULL)", (ARCHIVED_MATRIX, provenance, "6.0.0"))

    def records():
        for family, origin, dest, distance, duration, source, reason in tab(
            workbook[item["distance_sheet"]], item["columns"]
        ):
            total[family] += 1
            require(source == "osrm" and reason in (None, ""), "Unexpected archived fallback")
            require(math.isfinite(distance) and distance >= 0, "Invalid archived distance (km)")
            require(
                duration is None or math.isfinite(duration) and duration >= 0,
                "Invalid archived duration (s)",
            )
            if family in FAMILIES:
                left, right = FAMILIES[family]
                if {(left, origin), (right, dest)} & coordinate_mismatches:
                    continue
                included[family] += 1
                yield ARCHIVED_MATRIX, family, origin, dest, distance, duration, source
            else:
                require(family == "OC", "Unexpected archived family")

    db.executemany("INSERT INTO road_distance VALUES (?,?,?,?,?,?,?)", records())
    require(dict(total) == item["rows_by_family"], "Workbook route count differs from release")
    missing = db.execute(
        """
        SELECT count(*) FROM road_distance d LEFT JOIN route_requirement r
        USING(family,origin,destination)
        WHERE d.layer=? AND r.family IS NULL
    """,
        (ARCHIVED_MATRIX,),
    ).fetchone()[0]
    require(missing == 0, "Archived measurement is outside S8 road requirements")
    return total, included


def make_receipt(db, item, total, included, mismatches):
    comparison = db.execute(
        """
        SELECT count(*), count(a.distance_km),
               count(CASE WHEN abs(a.distance_km-s.distance_km)>? THEN 1 END),
               max(abs(a.distance_km-s.distance_km))
        FROM road_distance s LEFT JOIN road_distance a
        ON a.layer=? AND (a.family,a.origin,a.destination)=(s.family,s.origin,s.destination)
        WHERE s.layer=?
    """,
        (DISTANCE_TOLERANCE_KM, ARCHIVED_MATRIX, SELECTED_MATRIX),
    ).fetchone()
    require(comparison[2] == 0, "Archived and selected distances disagree")
    result = []
    for h, required, archived in db.execute(
        """
        SELECT p.h,count(*),count(a.distance_km)
        FROM population p JOIN route_requirement r ON r.first_h<=p.h
        LEFT JOIN road_distance a
        ON a.layer=? AND (a.family,a.origin,a.destination)=(r.family,r.origin,r.destination)
        GROUP BY p.h ORDER BY p.h
    """,
        (ARCHIVED_MATRIX,),
    ):
        result.append(
            {
                "h": h,
                "required": required,
                "archived": archived,
                "absent_from_archive": required - archived,
            }
        )
    return {
        "protocol": "S8C-h500-archived-matrix-v1",
        "workbook_sha256": item["workbook_sha256"],
        "audit_sha256": item["audit_sha256"],
        "archived_osrm_dataset": item["distance_provenance"]["dataset_id"],
        "full_workbook_rows_by_family": dict(total),
        "imported_rows_by_family": dict(included),
        "coordinate_conflicts_by_role": dict(
            sorted(Counter(role for role, _ in mismatches).items())
        ),
        "coordinate_tolerance_degrees": COORD_TOLERANCE,
        "selected_distinct_pairs": comparison[0],
        "selected_pairs_matched": comparison[1],
        "selected_pairs_conflicting": comparison[2],
        "max_selected_difference_km": comparison[3],
        "max_allowed_difference_km": DISTANCE_TOLERANCE_KM,
        "extension_requirements_coverage": result,
        "sqlite_integrity": "ok",
        "osrm_requests": 0,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("archive", "release_receipt", "source_database", "output_database", "receipt"):
        parser.add_argument(name, type=lambda p: Path(p).resolve())
    args = parser.parse_args()
    release = json.loads(args.release_receipt.read_bytes())
    workbook, item = load_archived_workbook(args.archive, release)
    args.output_database.touch(exist_ok=False)
    with closing(workbook), closing(sqlite3.connect(args.output_database)) as out:
        with closing(sqlite3.connect(args.source_database.as_uri() + "?mode=ro", uri=True)) as old:
            old.backup(out)
        with out:
            out.execute("PRAGMA foreign_keys=ON")
            mismatches = match_coordinates(out, archive_coordinates(workbook))
            total, included = import_matrix(out, workbook, item, mismatches)
            require(
                out.execute("PRAGMA foreign_key_check").fetchone() is None,
                "SQLite foreign key failure",
            )
            require(
                out.execute("PRAGMA integrity_check").fetchone() == ("ok",),
                "SQLite integrity failure",
            )
            result = make_receipt(out, item, total, included, mismatches)
    result["output_database_sha256"] = digest(args.output_database)
    with args.receipt.open("x", encoding="utf-8") as stream:
        json.dump(result, stream, indent=2)
        stream.write("\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
