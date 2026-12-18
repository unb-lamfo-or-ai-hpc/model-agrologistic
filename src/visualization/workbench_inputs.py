"""Validate and save a local quantity draft for the Agrologistic workbench."""

from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import math
from dataclasses import replace
from pathlib import Path

from src.logic.effective_baseline import decoded_key, identity, load_bundle, validate

COLUMNS = ("field", "key_json", "unit", "value")
FIELDS = ("supply", "demand_dom", "demand_exp")


def prepare_draft(data, config, csv_text):
    """Apply reviewed tonnes to existing keys, keeping the reference immutable."""
    reader = csv.DictReader(io.StringIO(csv_text))
    if reader.fieldnames != list(COLUMNS):
        raise ValueError("Expected CSV header: " + ",".join(COLUMNS))
    fields = [name + ("_s" if config.mode == "sto" else "") for name in FIELDS]
    maps = {name: getattr(data, name).copy() for name in fields}
    changes = []
    seen = set()
    for number, row in enumerate(reader, 2):
        name = row.get("field")
        try:
            if set(row) != set(COLUMNS) or name not in maps or row["unit"] not in {"t/period", "t"}:
                raise ValueError(
                    "Unknown quantity field or unit. Use tonnes per period (t/period)."
                )
            key = decoded_key(row["key_json"])
            if key not in maps[name]:
                raise ValueError("Unknown node, product, month, or scenario key.")
            if (name, key) in seen:
                raise ValueError("Repeated parameter key.")
            value = float(row["value"])
            if not math.isfinite(value) or value < 0:
                raise ValueError("Expected a finite, nonnegative quantity.")
        except (TypeError, ValueError) as error:
            raise ValueError(f"Row {number}: {error}") from error
        seen.add((name, key))
        if maps[name][key] != value:
            changes.append(
                {
                    "field": name,
                    "key": key,
                    "unit": "t/period",
                    "previous_value": maps[name][key],
                    "value": value,
                }
            )
            maps[name][key] = value
    edited = replace(data, **maps)
    effective = validate(edited, config)
    totals = []
    for scenario in data.scenarios if config.mode == "sto" else [None]:
        values = {
            name: math.fsum(
                v for key, v in mapping.items() if scenario is None or key[0] == scenario
            )
            for name, mapping in maps.items()
        }
        supply, domestic, export = (values[name] for name in fields)
        totals.append(
            {
                "scenario": scenario,
                "supply_t": supply,
                "domestic_demand_t": domestic,
                "export_demand_t": export,
                "supply_minus_total_demand_t": supply - domestic - export,
                "supply_minus_domestic_demand_t": supply - domestic,
            }
        )
    return {
        "schema": "agrologistic-input-draft-v1",
        "mode": config.mode,
        "base_effective_input_sha256": identity(data, config),
        "draft_effective_input_sha256": effective,
        "changes": changes,
        "quantity_totals": totals,
        "solver_admission": False,
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bundle", type=Path, required=True)
    parser.add_argument("--population", type=int, required=True)
    parser.add_argument("--mode", choices=("det", "sto"), required=True)
    parser.add_argument("--edits", type=Path, required=True)
    parser.add_argument(
        "--save", type=Path, help="Save a new local draft after validating the edits."
    )
    args = parser.parse_args(argv)
    source = args.edits.read_bytes()
    data, config = load_bundle(args.bundle, args.population, args.mode)
    draft = prepare_draft(data, config, source.decode("utf-8-sig"))
    draft["population"] = args.population
    draft["bundle_manifest_sha256"] = hashlib.sha256(
        (args.bundle / "manifest.json").read_bytes()
    ).hexdigest()
    draft["edits_csv_sha256"] = hashlib.sha256(source).hexdigest()
    record = json.dumps(draft, ensure_ascii=False, indent=2, allow_nan=False) + "\n"
    if args.save:
        destination = args.save.resolve()
        if destination.is_relative_to(args.bundle.resolve()):
            parser.error("Save the draft outside the reference bundle.")
        with destination.open("x", encoding="utf-8") as stream:
            stream.write(record)
    print(record, end="")


if __name__ == "__main__":
    main()
