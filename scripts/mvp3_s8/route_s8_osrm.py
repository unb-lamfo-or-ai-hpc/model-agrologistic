"""Stage directed W distances from a user-provided OSRM Table service."""

import argparse
import csv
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


def node_lists(db, h):
    warehouses = db.execute("SELECT warehouse FROM member WHERE h=? ORDER BY position", (h,))
    answer = {"warehouse": [r[0] for r in warehouses]}
    for role in ("origin", "customer"):
        answer[role] = [
            r[0] for r in db.execute("SELECT id FROM node WHERE role=? ORDER BY id", (role,))
        ]
    return answer


def route_blocks(db, h, family, client):
    first, second = ROLES[family]
    nodes = node_lists(db, h)
    coordinates = {
        (role, key): (lon, lat)
        for role, key, lon, lat in db.execute("SELECT role,id,longitude,latitude FROM node")
    }
    destinations = list(batched(nodes[second], 45, strict=False))
    for origins in batched(nodes[first], 45, strict=False):
        for targets in destinations:
            result = client.get_distance_matrix_detailed(
                [coordinates[first, key] for key in origins],
                [coordinates[second, key] for key in targets],
            )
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
        with pending.open("x", encoding="utf-8", newline="") as file:
            writer = csv.writer(file)
            writer.writerow(
                ["family", "origin", "destination", "distance_m", "duration_s", "source"]
            )
            writer.writerows(route_blocks(db, args.h, args.family, client))
    pending.rename(args.output)


if __name__ == "__main__":
    main()
