"""MVP3.0 h215/P0/K4 value-of-information inputs and evidence, without a solver."""
from __future__ import annotations

import json
import math
import re
import tarfile
from dataclasses import replace
from pathlib import PurePosixPath

from src.logic.effective_baseline import load_bundle, seal
from src.logic.mathematical_contract import canonical_hash, scenario_projection
from src.logic.mvp3_chronology import chronological_baseline, require_calendar_order
from src.logic.mvp3_s1i import KEY, prepare_case
from src.logic.run_integrity import file_sha256

POPULATION = 215
K = 4
PROFILE = "P0"
STUDY_SCHEMA = "agrologistic-mvp3-vss-evpi-v1"
ARCHIVES = {
    "sto": (2307824, "d3c3daf569db1aaccec959e68910a3e8c26ed3888e12f212c59c7c2f010a8c69"),
    "det": (2305484, "8ff3295d2a7e9279a3df067c45c76c833b5d7958746d1fb8e6eb4ab0110de576"),
}
QUANTITIES = ("supply", "demand_dom", "demand_exp")
RESULT_FIELD = re.compile(rb'(?m)^(?:  "([a-zA-Z_]+)": |})')


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def write(path, value):
    with path.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(value, stream, indent=2, allow_nan=False)
        stream.write("\n")


def seal_record(payload):
    return {**payload, "sha256": canonical_hash(payload)}


def read_record(path):
    record = read(path)
    digest = record.pop("sha256")
    if canonical_hash(record) != digest:
        raise ValueError(f"Record integrity differs: {path}")
    return {**record, "sha256": digest}


def first_stage(rows):
    """Keep all six investment decisions for each warehouse, including zeros."""
    columns = ("open", "candidate_capacity", "expand", "expansion_capacity", "bulkify",
               "bulk_capacity")
    plan = {}
    for row in rows:
        warehouse = row["warehouse"]
        if warehouse in plan:
            raise ValueError(f"Duplicate investment row: {warehouse}")
        values = {}
        for index, column in enumerate(columns):
            value = float(row[column])
            if not math.isfinite(value):
                raise ValueError(f"Nonfinite investment: {warehouse}/{column}")
            if index % 2 == 0:
                rounded = round(value)
                if rounded not in (0, 1) or abs(value - rounded) > 1e-5:
                    raise ValueError(f"Nonbinary investment: {warehouse}/{column}")
                value = rounded
            elif value < 0:
                raise ValueError(f"Negative capacity: {warehouse}/{column}")
            values[column] = value
        plan[warehouse] = values
    if not plan:
        raise ValueError("Missing first-stage vector.")
    return plan


def expected_inputs(data):
    """Weight primitive arrays before chronological availability is recomputed."""
    means = {
        name: {
            key: math.fsum(
                data.scenario_prob[s] * getattr(data, name + "_s")[s, *key]
                for s in data.scenarios
            )
            for key in getattr(data, name)
        }
        for name in QUANTITIES
    }
    return replace(scenario_projection(data, data.scenarios[0]), **means)


def load_baseline(bundle, mode):
    data, config = load_bundle(bundle, POPULATION, mode)
    return chronological_baseline(data, config)[0], config


def case_inputs(baseline, config, component, scenario=None):
    if component in ("rp", "eev"):
        data = baseline
    else:
        provenance = baseline.metadata["effective_baseline"].copy()
        provenance.pop("input_sha256")
        data = (
            expected_inputs(baseline)
            if component == "ev"
            else scenario_projection(baseline, scenario)
        )
        config = replace(config, mode="det")
        data = seal(data, config, provenance)
    data = prepare_case(data, config, K=K, profile=PROFILE)
    require_calendar_order(data)
    return data, config


def reference_result(stream, fields):
    """Read selected top-level values from the archived indent=2 single-case export."""
    selected = {}
    field = None
    chunks = bytearray()
    tail = b""
    while block := stream.read(4 * 1024 * 1024):
        raw = tail + block
        boundary = raw.rfind(b"\n") + 1
        raw, tail = raw[:boundary], raw[boundary:]
        offset = 0
        for match in RESULT_FIELD.finditer(raw):
            if field in fields:
                chunks.extend(raw[offset:match.start()])
                selected[field] = json.loads(chunks.strip().removesuffix(b","))
                chunks.clear()
                if selected.keys() == fields:
                    return selected
            field = match[1].decode() if match[1] else None
            offset = match.end()
        if field in fields:
            chunks.extend(raw[offset:])
    raise ValueError(f"Missing archived result fields: {sorted(fields - selected.keys())}")


def archive_evidence(path, mode, data):
    """Reuse only the known validated reference archive and its matched algebra input."""
    job, expected_sha = ARCHIVES[mode]
    if file_sha256(path) != expected_sha:
        raise ValueError(f"{mode} reference archive SHA-256 differs from accepted job {job}.")
    fields = {"case.json", "summary.json", "chronology.json", "result.json"}
    result_fields = {"cost_breakdown", "metrics", "metadata"}
    if mode == "det":
        result_fields.add("warehouse_decisions")
    found = {}
    with tarfile.open(path, "r|gz") as archive:
        for member in archive:
            location = PurePosixPath(member.name)
            if (
                len(location.parts) == 2
                and location.parent.name == f"P0-{mode}-K{K}"
                and location.name in fields and member.isfile()
            ):
                if location.name in found:
                    raise ValueError(f"Duplicate reference archive member: {location.name}")
                with archive.extractfile(member) as stream:
                    found[location.name] = (
                        reference_result(stream, result_fields)
                        if location.name == "result.json" else json.load(stream)
                    )
    case, result = found["case.json"]["case"], found["summary.json"]
    chronology = found["chronology.json"]
    original_calendar_sha = chronology.pop("sha256")
    current_calendar = data.metadata["mvp3_chronology"]
    expected_case = data.metadata[KEY]
    if (
        set(found) != fields
        or any(case[key] != expected_case[key] for key in (
            "mode", "profile", "K", "effective_input_sha256", "source_input_sha256",
            "shipping_penalty_BRL_t", "availability_tonnes",
        ))
        or (result["mode"], result["profile"], result["K"]) != (mode, PROFILE, K)
        or result["independent_validation"] != "accepted" or not result["has_solution"]
        or result["chronology_sha256"] != original_calendar_sha
        or canonical_hash(chronology) != original_calendar_sha
        or chronology["corrected_periods"] != current_calendar["corrected_periods"]
        or chronology["corrected_input_sha256"] != current_calendar["corrected_input_sha256"]
    ):
        raise ValueError(f"Archived {mode} reference differs from the derived case or validation.")
    vector = found["result.json"]
    evidence = {
        "source": {
            "job": job, "archive_sha256": expected_sha, "engine_sha256": case["source_sha256"],
            "chronology_sha256": original_calendar_sha,
        },
        "status": result["status"], "validation": "accepted",
        "native_status": vector["metadata"]["gurobi_status_name"],
        "lower": finite(result["objective_bound"]), "upper": finite(result["objective"]),
        "relative_gap": result["common_relative_gap"],
        "cost_breakdown_BRL": vector["cost_breakdown"],
        "objective_components": vector["metrics"]["objective_values"],
    }
    if mode == "det":
        evidence["plan"] = first_stage(vector["warehouse_decisions"])
    return evidence


def input_id(data):
    return data.metadata[KEY]["effective_input_sha256"]


def study_manifest(bundle, rp_archive=None, det_archive=None):
    baseline, config = load_baseline(bundle, "sto")
    probabilities = {s: baseline.scenario_prob[s] for s in baseline.scenarios}
    components = {"rp": None, "ev": None, "eev": None, **{
        f"ws-{i:02}": s for i, s in enumerate(probabilities, 1)
    }}
    cases = {}
    for component, scenario in components.items():
        if component == "eev":
            cases[component] = cases["rp"].copy()
            continue
        data, _ = case_inputs(baseline, config, component, scenario)
        cases[component] = {"input_sha256": input_id(data), "scenario": scenario}
        if component == "rp" and rp_archive is not None:
            cases[component]["archive"] = archive_evidence(rp_archive, "sto", data)
    cases["eev"].pop("archive", None)
    matching = []
    det_identity = None
    if det_archive is not None:
        det, det_config = load_baseline(bundle, "det")
        det, _ = case_inputs(det, det_config, "rp")
        source = archive_evidence(det_archive, "det", det)
        det_identity = input_id(det)
        for component, spec in cases.items():
            if component not in ("rp", "eev") and spec["input_sha256"] == det_identity:
                spec["archive"] = source if component == "ev" else {
                    k: v for k, v in source.items() if k != "plan"
                }
                matching.append(component)
    return seal_record({
        "schema": STUDY_SCHEMA,
        "population": POPULATION, "profile": PROFILE, "K": K,
        "bundle": str(bundle), "bundle_manifest_sha256": file_sha256(bundle / "manifest.json"),
        "probabilities": probabilities, "cases": cases, "det_input_sha256": det_identity,
        "det_equivalent_components": matching,
    })


def finite(value):
    return value if value is not None and math.isfinite(value) else None


def interval(entries):
    """Combine one-sided lower bounds and independently validated upper bounds."""
    lowers = [row["lower"] for row in entries if row["lower"] is not None]
    uppers = [row["upper"] for row in entries if row["upper"] is not None]
    lower = max(lowers, default=None)
    upper = min(uppers, default=None)
    if lower is not None and upper is not None and lower > upper:
        if not math.isclose(lower, upper, rel_tol=1e-10, abs_tol=1e-5):
            raise ValueError("Reported bounds contradict a validated incumbent.")
        lower = upper
    return {"lower": lower, "upper": upper}


def weighted_intervals(probabilities, values):
    if set(probabilities) != set(values):
        raise ValueError("The WS scenario set differs from the declared probabilities.")
    return {
        side: math.fsum(p * values[s][side] for s, p in probabilities.items() if p > 0)
        if all(p == 0 or values[s][side] is not None for s, p in probabilities.items())
        else None
        for side in ("lower", "upper")
    }


def difference(left, right):
    end = {}
    for side, other in (("lower", "upper"), ("upper", "lower")):
        a, b = left[side], right[other]
        end[side] = a - b if a is not None and b is not None else None
    return end


def select_ev(entries):
    qualified = [row for row in entries if row["upper"] is not None and row.get("plan")]
    return min(qualified, key=lambda row: (row["upper"], canonical_hash(row["plan"])), default=None)
