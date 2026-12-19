"""Stage directed W distances from a user-provided OSRM Table service."""

import argparse
import csv
import math
import sqlite3
from contextlib import closing
from itertools import batched
from pathlib import Path

from src.logic.osrm import OSRMClient

ROLES = {
    "OD": ("origin", "warehouse"),
    "DC": ("warehouse", "customer"),
    "DD": ("warehouse", "warehouse"),
}
ARCHIVED_MATRIX = "mvp3-v020-archived-h500"
ARCHIVED_VERSION = "brazil-260901-osrm-v6.0.0-driving-mld"
FROZEN_COUNTS = {"OD": 18_500, "DC": 18_500, "DD": 249_500}


def node_lists(db, h):
    warehouses = db.execute("SELECT warehouse FROM member WHERE h=? ORDER BY position", (h,))
    answer = {"warehouse": [r[0] for r in warehouses]}
    for role in ("origin", "customer"):
        answer[role] = [
            r[0] for r in db.execute("SELECT id FROM node WHERE role=? ORDER BY id", (role,))
        ]
    return answer


def coordinates_by_node(db):
    return {
        (role, key): (lon, lat)
        for role, key, lon, lat in db.execute("SELECT role,id,longitude,latitude FROM node")
    }


def route_plan(db, h, family, incremental):
    """Exclude the complete old-to-old h500 block only in the incremental mode."""
    first, second = ROLES[family]
    nodes = node_lists(db, h)
    if not incremental:
        return [(nodes[first], nodes[second])]
    baseline = set(node_lists(db, 500)["warehouse"])
    additional = [site for site in nodes["warehouse"] if site not in baseline]
    original = [site for site in nodes["warehouse"] if site in baseline]
    if family == "OD":
        return [(nodes["origin"], additional)]
    if family == "DC":
        return [(additional, nodes["customer"])]
    return [(original, additional), (additional, nodes["warehouse"])]


def require_archive(db, family, dataset_id):
    source = db.execute(
        "SELECT provenance FROM road_layer WHERE id=?", (ARCHIVED_MATRIX,)
    ).fetchone()
    if source != (dataset_id,):
        raise ValueError("Incremental routing requires the archived h500 dataset identity.")
    count = db.execute(
        "SELECT count(*) FROM road_distance WHERE layer=? AND family=?", (ARCHIVED_MATRIX, family)
    ).fetchone()[0]
    if count != FROZEN_COUNTS[family]:
        raise ValueError("Incomplete archived h500 family.")


def verify_live_archive_samples(db, family, client):
    """Verify fresh endpoint responses for three ordered anchors before incremental acquisition."""
    first, second = ROLES[family]
    coordinates = coordinates_by_node(db)
    for fraction in (1, 5, 9):
        origin, target, distance_km, duration_s = db.execute(
            """SELECT origin,destination,distance_km,duration_s FROM road_distance
               WHERE layer=? AND family=? ORDER BY origin,destination LIMIT 1 OFFSET ?""",
            (ARCHIVED_MATRIX, family, FROZEN_COUNTS[family] * fraction // 10),
        ).fetchone()
        result = client.get_distance_matrix_detailed(
            [coordinates[first, origin]], [coordinates[second, target]]
        )
        duration_match = (
            result.durations_s[0][0] is None
            if duration_s is None
            else result.durations_s[0][0] is not None
            and math.isclose(result.durations_s[0][0], duration_s, rel_tol=0, abs_tol=1e-6)
        )
        if (
            result.request_count != 1
            or result.data_versions != (ARCHIVED_VERSION,)
            or result.sources[0][0] != "osrm"
            or not math.isclose(
                result.distances_m[0][0], distance_km * 1000, rel_tol=0, abs_tol=1e-6
            )
            or not duration_match
        ):
            raise ValueError(f"Live OSRM does not reproduce an archived {family} anchor.")


def route_blocks(db, h, family, client, *, incremental=False):
    first, second = ROLES[family]
    coordinates = coordinates_by_node(db)
    for left, right in route_plan(db, h, family, incremental):
        destinations = list(batched(right, 45, strict=False))
        for origins in batched(left, 45, strict=False):
            for targets in destinations:
                result = client.get_distance_matrix_detailed(
                    [coordinates[first, key] for key in origins],
                    [coordinates[second, key] for key in targets],
                )
                if incremental and result.data_versions != (ARCHIVED_VERSION,):
                    raise ValueError("Unexpected OSRM data version in extension batch.")
                for i, origin in enumerate(origins):
                    for j, target in enumerate(targets):
                        if family == "DD" and origin == target:
                            continue
                        if result.sources[i][j] != "osrm":
                            raise ValueError(f"No accepted OSRM measurement for {family}")
                        yield (
                            family,
                            origin,
                            target,
                            result.distances_m[i][j],
                            result.durations_s[i][j],
                            "osrm",
                        )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("database", type=lambda p: Path(p).resolve())
    parser.add_argument("output", type=Path)
    parser.add_argument("--h", choices=(600, 700, 800, 900), type=int, required=True)
    parser.add_argument("--family", choices=ROLES, required=True)
    parser.add_argument("--base-url", required=True)
    parser.add_argument("--dataset-id", required=True)
    parser.add_argument("--cache", type=Path, required=True)
    parser.add_argument(
        "--incremental-h500",
        action="store_true",
        help="Verify the archived OSRM identity and measure only added pairs.",
    )
    args = parser.parse_args()
    if args.output.exists():
        raise FileExistsError(args.output)
    client = OSRMClient(
        base_url=args.base_url,
        dataset_id=args.dataset_id,
        cache_path=args.cache,
        max_table_size=90,
        fallback_on_no_route=False,
    )
    pending = args.output.with_suffix(args.output.suffix + ".partial")
    with closing(sqlite3.connect(args.database.as_uri() + "?mode=ro", uri=True)) as db:
        if args.incremental_h500:
            require_archive(db, args.family, args.dataset_id)
            probe = OSRMClient(
                base_url=args.base_url, dataset_id=args.dataset_id, fallback_on_no_route=False
            )
            verify_live_archive_samples(db, args.family, probe)
        with pending.open("x", encoding="utf-8", newline="") as file:
            writer = csv.writer(file)
            writer.writerow(
                ["family", "origin", "destination", "distance_m", "duration_s", "source"]
            )
            writer.writerows(
                route_blocks(db, args.h, args.family, client, incremental=args.incremental_h500)
            )
    pending.rename(args.output)


if __name__ == "__main__":
    main()
