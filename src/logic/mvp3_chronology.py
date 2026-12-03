"""Explicit calendar-order derivative of a sealed baseline; never edit source files."""
from __future__ import annotations

import copy
import re
from dataclasses import replace

from src.logic.effective_baseline import seal, validate
from src.logic.mathematical_contract import canonical_hash

SCHEMA = "agrologistic-mvp3-calendar-month-order-v1"
KEY = "mvp3_chronology"


def calendar_months(periods):
    """Accept unique, consecutive YYYY-MM months; do not infer or fill missing data."""
    values = list(periods)
    if not values or len(set(values)) != len(values) or any(
        not isinstance(t, str) or re.fullmatch(r"[0-9]{4}-(0[1-9]|1[0-2])", t) is None
        or t.startswith("0000-") for t in values
    ):
        raise ValueError("Chronology requires unique calendar months in YYYY-MM format.")
    ordered = sorted(values)
    indices = [int(t[:4]) * 12 + int(t[5:]) - 1 for t in ordered]
    if any(b != a + 1 for a, b in zip(indices, indices[1:], strict=False)):
        raise ValueError("Chronology has missing months; no periods or quantities are invented.")
    return ordered


def chronological_baseline(data, config):
    """Reseal only period order, retaining every keyed value, unit and model setting."""
    original = data.metadata.get("effective_baseline", {})
    if (
        original.get("scenario_id") != "baseline" or "specification" in original
        or KEY in data.metadata or "mvp3_s1i" in data.metadata
    ):
        raise ValueError("Derive chronology once from the original neutral baseline.")
    original_hash = validate(data, config)
    if original_hash != original.get("input_sha256"):
        raise ValueError("Original baseline changed before the chronology derivative.")
    before = list(data.periods)
    ordered = calendar_months(before)
    derivation = {
        "schema": SCHEMA,
        "source_input_sha256": original_hash,
        "source_bundle_manifest_sha256": original.get("bundle_manifest_sha256"),
        "original_periods": before,
        "corrected_periods": ordered,
        "backward_edges_removed": [
            [a, b] for a, b in zip(before, before[1:], strict=False) if a > b
        ],
        "changed_fields": ["periods"] if ordered != before else [],
        "parameter_keys_values_units_preserved": True,
        "initial_inventory_policy": "original_initial_inventory_at_first_calendar_month",
        "original_files_modified": False,
    }
    provenance = copy.deepcopy(original)
    provenance.pop("input_sha256", None)
    provenance[KEY] = copy.deepcopy(derivation)
    corrected = seal(replace(data, periods=ordered), config, provenance)
    report = {**derivation,
              "corrected_input_sha256": corrected.metadata["effective_baseline"]["input_sha256"]}
    report["sha256"] = canonical_hash(report)
    corrected.metadata[KEY] = copy.deepcopy(report)
    return corrected, report


def require_calendar_order(data):
    """Check the derived sequence at the single-case entry, before native construction."""
    ordered = calendar_months(data.periods)
    report = data.metadata.get(KEY, {})
    payload = {k: v for k, v in report.items() if k != "sha256"}
    if (
        data.periods != ordered or report.get("schema") != SCHEMA
        or report.get("corrected_periods") != ordered
        or report.get("sha256") != canonical_hash(payload)
    ):
        raise ValueError("Missing or changed explicit calendar chronology derivative.")
