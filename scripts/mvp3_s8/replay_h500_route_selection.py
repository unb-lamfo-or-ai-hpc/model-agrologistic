"""Compare a fresh route selection with the frozen h500 chronological graph."""

import argparse
import json
import sqlite3
import sys
from contextlib import closing
from hashlib import sha256
from itertools import product
from pathlib import Path

SOURCE = "a24f8c0030f692e1737d5bdce856f06ac5d07348eb64665cba8481cbc978c7d4"
MANIFEST = "4889bfee9928c86d91319edbbfca46c6be847f45898cae40f62f9b17c3861354"
ARCHIVE = "mvp3-v020-archived-h500"


def replay(args):
    sys.path.insert(0, str(args.source.resolve()))
    from src.logic.effective_baseline import load_bundle
    from src.logic.parametric_scenarios import source_identity
    from src.logic.route_filtering import select_routes

    if (
        source_identity() != SOURCE
        or sha256((args.bundle / "manifest.json").read_bytes()).hexdigest() != MANIFEST
    ):
        raise ValueError("Unexpected frozen h500 source or normalized input manifest")
    model, config = load_bundle(args.bundle, 500, "sto")
    expected = select_routes(model, config)
    model.metadata.pop("_frozen_routes")
    with closing(sqlite3.connect(args.database.as_uri() + "?mode=ro", uri=True)) as db:
        for family, size in (("od", 18_500), ("dc", 18_500), ("dd", 249_500)):
            distances = {
                (origin, target): km
                for origin, target, km in db.execute(
                    """SELECT origin,destination,distance_km FROM road_distance
                       WHERE layer=? AND family=?""",
                    (ARCHIVE, family.upper()),
                )
            }
            if len(distances) != size:
                raise ValueError(f"Incomplete archived {family.upper()} distances")
            setattr(model, f"dist_{family}", distances)
            setattr(
                model,
                f"routes_{family}",
                {
                    (origin, target, product_id)
                    for (origin, target), product_id in product(distances, model.products)
                },
            )
    current = select_routes(model, config)
    report = {}
    for family in ("od", "dc", "dd", "oc"):
        reference = getattr(expected, family)
        selected = getattr(current, family)
        report[family.upper()] = {
            "frozen": len(reference),
            "replayed": len(selected),
            "only_frozen": len(reference - selected),
            "only_replayed": len(selected - reference),
            "repair_replayed": len(getattr(current, f"repair_{family}")),
        }
    return {
        "protocol": "h500-archival-route-selection-replay-v1",
        "source_sha256": SOURCE,
        "manifest_sha256": MANIFEST,
        "policy": config.route_filter_strategy,
        "fraction": config.pareto_fraction,
        "families": report,
        "same_frozen_arc_sets": all(
            r["only_frozen"] == r["only_replayed"] == 0 for r in report.values()
        ),
        "models_solved": 0,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("source", "bundle", "database", "receipt"):
        parser.add_argument(key, type=lambda p: Path(p).resolve())
    args = parser.parse_args()
    result = replay(args)
    with args.receipt.open("x", encoding="utf-8") as stream:
        json.dump(result, stream, indent=2)
        stream.write("\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
