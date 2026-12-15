"""Reconcile the archived chronological campaign. No solver or scheduler imports."""

import argparse
import csv
import hashlib
import io
import json
import sys
import tarfile
import zipfile
from collections import Counter, defaultdict
from decimal import Decimal
from math import fsum, isclose
from pathlib import Path

INVESTMENT = (
    "opening",
    "candidate_capacity",
    "expansion_fixed",
    "expansion_variable",
    "bulkification_fixed",
    "bulkification_variable",
)
TRANSPORT = ("transport_od", "transport_dc", "transport_dd", "transport_oc")
PENALTIES = ("unmet_demand", "emergency_static", "emergency_reception", "emergency_shipping")
COMPONENTS = (*INVESTMENT, *TRANSPORT, "storage", *PENALTIES)
CAPACITY_TOL = 1e-5 / (1 - 1e-8)
RATES = {"domestic": 90000, "static": 45000, "reception": 45000, "shipping": 45000}
PARAMETERS = {
    "static_capacity",
    "reception_capacity",
    "shipping_capacity",
    "initial_inventory",
    "max_candidate_capacity",
    "max_expand_capacity",
    "max_bulk_capacity",
    "opening_fixed_cost",
    "candidate_capacity_cost",
    "expand_fixed_cost",
    "expand_variable_cost",
    "bulk_fixed_cost",
    "bulk_variable_cost",
    "scenario_prob",
}
DECISIONS = (
    "open",
    "candidate_capacity",
    "expand",
    "expansion_capacity",
    "bulkify",
    "bulk_capacity",
)


def read_json(path):
    return json.loads(path.read_bytes())


def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def must(condition, detail):
    if not condition:
        raise ValueError(detail)


def archive_header(path, scan=None):
    """Read metadata and decisions from the beginning of the result member."""
    with tarfile.open(path, "r|gz") as archive:
        request = None
        for member in archive:
            if member.name.endswith("/request.json"):
                request = json.load(archive.extractfile(member))
            if not member.name.endswith("/result.json"):
                continue
            stream = archive.extractfile(member)
            raw = stream.read(256 * 1024)
            end = raw.index(b"\n  ],", raw.index(b'"warehouse_decisions"')) + len(b"\n  ]")
            header = json.loads(raw[:end] + b"\n}")
            if scan is not None:
                scan(io.BufferedReader(PrefixedStream(raw, stream)), header)
            return request, header
    raise ValueError(f"Result member missing: {path.name}")


class PrefixedStream(io.RawIOBase):
    """Replay the bytes already consumed to read the result header."""

    def __init__(self, prefix, stream):
        self.prefix = io.BytesIO(prefix)
        self.stream = stream

    def readable(self):
        return True

    def readinto(self, target):
        n = self.prefix.readinto(target)
        if n:
            return n
        tail = self.stream.read(len(target))
        target[: len(tail)] = tail
        return len(tail)


def frozen_parameters(bundle):
    with zipfile.ZipFile(bundle) as archive:
        root = "inputs/normalized-v2/"
        manifest = archive.read(root + "manifest.json")
        digest = hashlib.sha256(manifest).hexdigest()
        must(
            digest == "4889bfee9928c86d91319edbbfca46c6be847f45898cae40f62f9b17c3861354",
            "Unexpected normalized input release",
        )
        raw = archive.read(root + "parameters.csv")
        must(
            hashlib.sha256(raw).hexdigest() == json.loads(manifest)["files"]["parameters.csv"],
            "Normalized parameters digest",
        )
    result = defaultdict(dict)
    for row in csv.DictReader(io.StringIO(raw.decode("utf-8"))):
        if row["field"] in PARAMETERS:
            key = json.loads(row["key_json"])
            key = tuple(key) if isinstance(key, list) else key
            result[int(row["population"]), row["mode"], row["field"]][key] = float(row["value"])
    return result, digest


def candidate_audit(path, params, reader_type, report):
    audited = []
    counts = Counter()
    tracked = defaultdict(lambda: defaultdict(list))
    raw_hits = defaultdict(Counter)

    def scan(stream, header):
        decisions = {d["warehouse"]: d for d in header["warehouse_decisions"] if d["is_candidate"]}
        audited.extend(
            d
            for d in decisions.values()
            if d["open"] > 0.5 and d["candidate_capacity"] <= CAPACITY_TOL
        )
        ids = {d["warehouse"] for d in audited}
        reader = reader_type(stream)
        for family in ("flows", "inventories", "unmet_demand", "emergency_capacity"):
            for rec in reader.records(family, counts):
                value = rec["value"]
                if family == "flows":
                    route = rec["route_type"]
                    inbound = (
                        rec.get("warehouse_to")
                        if route == "DD"
                        else (rec.get("warehouse") if route == "OD" else None)
                    )
                    outbound = (
                        rec.get("warehouse_from")
                        if route == "DD"
                        else (rec.get("warehouse") if route == "DC" else None)
                    )
                    for code, side in ((inbound, "received"), (outbound, "shipped")):
                        if code in ids:
                            tracked[code][rec["period"], side].append(value)
                            raw_hits[code][side] += 1
                elif family in ("inventories", "emergency_capacity") and rec["warehouse"] in ids:
                    kind = "stock" if family == "inventories" else rec["capacity_type"]
                    tracked[rec["warehouse"]][rec["period"], kind].append(value)
                    raw_hits[rec["warehouse"]][kind] += 1
        for family, count in counts.items():
            must(
                count == report["dense_coverage"]["vectors"][family]["expected"],
                ("Original vector row coverage differs", family, count),
            )

    _, head = archive_header(path, scan)
    must(len(audited) == 4, "Expected four opened candidates without installed capacity")
    candidates = [d for d in head["warehouse_decisions"] if d["is_candidate"]]
    results = []
    for decision in audited:
        w = decision["warehouse"]

        def rate(field, warehouse=w):
            return params[215, "det", field].get(warehouse, 0.0)

        periods = tracked[w]
        totals = {
            kind: fsum(x for (_, k), vv in periods.items() if k == kind for x in vv)
            for kind in ("received", "shipped", "static", "reception", "shipping")
        }
        initial = fsum(
            v for (wh, _), v in params[215, "det", "initial_inventory"].items() if wh == w
        )
        row = {
            "warehouse": w,
            "open": decision["open"],
            "candidate_capacity_t": decision["candidate_capacity"],
            "regular_static_t": decision["candidate_capacity"] + rate("static_capacity"),
            "initial_stock_t": initial,
            "final_stock_t": fsum(periods.get(("2025-12", "stock"), [])),
            "peak_stock_t": max(
                (fsum(v) for (_, k), v in periods.items() if k == "stock"), default=0.0
            ),
            "receive_regular_t_day": rate("reception_capacity")
            + 0.2 * decision["candidate_capacity"],
            "ship_regular_t_day": rate("shipping_capacity") + 0.2 * decision["candidate_capacity"],
            **totals,
            "fixed_open_cost_BRL": rate("opening_fixed_cost"),
            "variable_capacity_BRL_t": rate("candidate_capacity_cost"),
            "objective_contribution_BRL": (
                decision["open"] * rate("opening_fixed_cost")
                + decision["candidate_capacity"] * rate("candidate_capacity_cost")
            ),
            "candidate_limit_at_K4_t": 4 * rate("max_candidate_capacity"),
            "exported_nonzero_activity_rows": sum(raw_hits[w].values()),
        }
        must(
            all(
                row[k] == 0
                for k in (
                    "candidate_capacity_t",
                    "regular_static_t",
                    "initial_stock_t",
                    "final_stock_t",
                    "peak_stock_t",
                    "receive_regular_t_day",
                    "ship_regular_t_day",
                    *totals,
                    "fixed_open_cost_BRL",
                    "objective_contribution_BRL",
                    "exported_nonzero_activity_rows",
                )
            ),
            row,
        )
        results.append(row)
    return {
        "rows": results,
        "vector_counts": dict(counts),
        "open_flags": sum(d["open"] > 0.5 for d in candidates),
        "installed": sum(d["candidate_capacity"] > CAPACITY_TOL for d in candidates),
    }


def reconciliation(case, job, raw, reconstructed, summary, validation, source):
    must(set(raw) == set(reconstructed) == set(COMPONENTS), (case, "component set"))
    incumbent, bound = summary["objective"], summary["objective_bound"]
    expected = fsum(reconstructed.values())
    tolerance = 1e-5 + 1e-8 * max(abs(incumbent), abs(expected))
    residual = expected - incumbent
    native_residual = fsum(raw.values()) - incumbent
    must(
        abs(residual) <= tolerance and abs(native_residual) <= tolerance,
        (case, residual, native_residual, tolerance),
    )
    gap = summary["common_relative_gap"]
    must(
        isclose((incumbent - bound) / abs(incumbent), gap, abs_tol=5e-11, rel_tol=1e-8),
        (case, "bound disagrees with published gap"),
    )
    amounts = {
        k: fsum(reconstructed[x] for x in terms)
        for k, terms in (
            ("investment", INVESTMENT),
            ("transport", TRANSPORT),
            ("penalties", PENALTIES),
            ("economic", (*INVESTMENT, *TRANSPORT, "storage")),
        )
    }
    weights = summary.get("mode", "sto")
    return {
        "case": case,
        "job": str(job),
        "solver_status": summary["status"],
        "validation": validation,
        "source": source,
        "native_components_BRL": raw,
        "reconstructed_components_BRL": reconstructed,
        "incumbent_BRL": incumbent,
        "bound_BRL": bound,
        "gap_fraction": gap,
        "reconstructed_BRL": expected,
        "residual_BRL": residual,
        "native_component_residual_BRL": native_residual,
        "tolerance_BRL": tolerance,
        "probability_basis": weights,
        **amounts,
    }


def check_value_information(directory, archive_dir, native, scale, result_rows):
    summary = read_json(directory / "sintese.json")
    bounds = read_csv(directory / "limites-por-componente.csv")
    local = {r["case"]: r for r in read_csv(directory / "casos-locais.csv")}
    ev_decisions = None
    selected = {}
    for row in bounds:
        case, job = row["case"], row["job"]
        if case in ("rp", "ws-05"):
            key = "sto/P0/K4" if case == "rp" else "det/P0/K4"
            ref = native[key]
            must(
                ref["job"] == job
                and ref["incumbent_BRL"] == float(row["upper_BRL"])
                and ref["bound_BRL"] == float(row["lower_BRL"]),
                (case, "reuse"),
            )
            continue
        (path,) = archive_dir.glob(f"*voi-{case}-terminal-{job}.tgz")
        digest = sha(path)
        must(digest == local[case]["archive_sha256"], (case, "archive digest"))
        request, header = archive_header(path)
        must(
            request["study_sha256"] == summary["study_sha256"]
            and str(request["slurm_job"]) == job
            and request["scenario"] == (row["scenario"] or None)
            and request["component"] == case
            and header["objective_value"] == float(row["upper_BRL"]),
            (case, "case identity"),
        )
        selected[case] = digest
        decisions = {
            d["warehouse"]: {k: d[k] for k in DECISIONS} for d in header["warehouse_decisions"]
        }
        if case == "ev":
            ev_decisions = decisions
        if case == "eev":
            must(
                request["ev_plan_sha256"] == summary["ev_plan_sha256"]
                and ev_decisions is not None
                and set(ev_decisions) == set(request["ev_plan"]) == set(decisions),
                "EV plan identity",
            )
            for w, d in request["ev_plan"].items():
                must(
                    all(
                        isclose(ev_decisions[w][k], d[k], abs_tol=1e-5, rel_tol=1e-8)
                        and isclose(decisions[w][k], d[k], abs_tol=1e-5, rel_tol=1e-8)
                        for k in DECISIONS
                    ),
                    (w, "EV fixed in EEV"),
                )
        independently_reconstructed = (
            summary["eev_cost_BRL"] if case == "eev" else (header["cost_breakdown"])
        )
        result_rows.append(
            reconciliation(
                case,
                job,
                header["cost_breakdown"],
                independently_reconstructed,
                {
                    "objective": float(row["upper_BRL"]),
                    "objective_bound": float(row["lower_BRL"]),
                    "status": row["native_status"],
                    "common_relative_gap": header["mip_gap"],
                    "mode": "sto" if case == "eev" else "det",
                },
                row["validation"],
                "Independent validation" if case == "eev" else "Native objective and component sum",
            )
        )
    scenarios = [r for r in bounds if r["case"].startswith("ws-")]
    probabilities = scale["215"]["service_by_scenario"]
    weights = {r["scenario"]: r["probability"] for r in probabilities}
    must(
        len(scenarios) == len(weights) == 9
        and {r["scenario"] for r in scenarios} == set(weights)
        and all(float(r["probability"]) == weights[r["scenario"]] == 1 / 9 for r in scenarios),
        "WS scenario probabilities or coverage differ",
    )
    indexed = {r["case"]: r for r in bounds}
    ws_lower = sum(Decimal(r["lower_BRL"]) for r in scenarios) / Decimal(9)
    ws_upper = sum(Decimal(r["upper_BRL"]) for r in scenarios) / Decimal(9)
    rp_lower, rp_upper = [Decimal(indexed["rp"][f"{side}_BRL"]) for side in ("lower", "upper")]
    eev_lower, eev_upper = [Decimal(indexed["eev"][f"{side}_BRL"]) for side in ("lower", "upper")]
    intervals = {
        "vss": (eev_lower - rp_upper, eev_upper - rp_lower),
        "evpi": (rp_lower - ws_upper, rp_upper - ws_lower),
    }
    for key, values in intervals.items():
        for side, value in zip(("lower", "upper"), values, strict=True):
            must(
                abs(value - Decimal(summary["metrics_BRL"][key][side])) < Decimal("0.01"),
                (key, side, value),
            )
    return {
        "metrics_BRL": {k: [float(x) for x in v] for k, v in intervals.items()},
        "ws_bounds_BRL": [float(ws_lower), float(ws_upper)],
        "ev_plan_sha256": summary["ev_plan_sha256"],
        "weights_verified": weights,
        "new_archive_digests": selected,
        "rp_components": summary["rp_objective_components"],
        "eev_components": summary["eev_objective_components"],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=Path.cwd())
    parser.add_argument("--archives", type=Path, required=True)
    parser.add_argument("--bundle", type=Path, required=True)
    parser.add_argument("--s6", type=Path, required=True)
    parser.add_argument("--replication", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    evidence = args.repo / "docs/evidence"
    a1 = evidence / "mvp3_a1_a5_20261203"
    a1_manifest = read_json(a1 / "manifest.json")
    for name, digest in a1_manifest["files"].items():
        must(sha(a1 / name) == digest, ("A1–A5 manifest", name))
    sys.path.insert(0, str(args.repo / "scripts"))
    from synthesize_mvp3_a1_a5 import VectorReader, case_reports

    params, manifest = frozen_parameters(args.bundle)
    scale = read_json(evidence / "mvp3_sto_scale_synthesis_20261207.json")["cases"]
    digests, native, economics, decisions = {}, {}, [], {}
    audit = None
    costs = defaultdict(dict)
    jobs = {
        r["case"]: r["job"]
        for r in read_csv(evidence / "mvp3_resources_20261205/h215_run_resources.csv")
        if r["accepted_vector"] == "True"
    }
    for r in read_csv(a1 / "A3_cost_components.csv"):
        costs[r["case"]][r["component"]] = float(r["BRL"])
    for case, path, review, raw_path in case_reports():
        key = case["case"]
        job = jobs[key]
        expected_sha = review["archive"].get("sha256") or review["archive"]["actual_sha256"]
        archive = args.archives / raw_path.name
        digest = sha(archive)
        must(digest == expected_sha, (key, "archive hash"))
        digests[key] = digest
        summary, validation = review["summary"], review["validation"]
        must(validation["status"] == "accepted" and validation["failed_check_count"] == 0, key)
        coefficients = validation["reconstructed_costs"]
        must(coefficients == costs[key], (key, "A3 differs from independent validator"))
        request, head = archive_header(archive)
        must(
            head["objective_value"] == summary["objective"]
            and request["mode"] == case["mode"]
            and request["K"] == int(case["K"])
            and request["allocation"]["SLURM_JOB_ID"] == job,
            (key, "archive case identity"),
        )
        record = reconciliation(
            key, job, head["cost_breakdown"], coefficients, summary, "accepted", path.name
        )
        record.update(
            {
                "archive_sha256": digest,
                "source_sha256": request["source_sha256"],
                "input_sha256": review.get("case", review.get("case_identity", {})).get(
                    "input_sha256", summary.get("corrected_baseline_input_sha256")
                ),
            }
        )
        native[key] = record
        economics.append(record)
        if key == "det/P0/K4":
            audit = candidate_audit(archive, params, VectorReader, review)
    must(audit is not None, "DET/P0/K4 missing")
    for population in (300, 400, 500):
        key = f"h{population}/sto/P0/K4"
        source = scale[str(population)]
        job = str(source["job"])
        (archive,) = args.archives.glob(f"*h{population}-P0-sto-K4-*-{job}.tgz")
        digest = sha(archive)
        must(digest == source["archive_sha256_local"], (key, "archive digest"))
        digests[key] = digest
        req, head = archive_header(archive)
        must(
            req["population"] == population
            and req["K"] == 4
            and req["allocation"]["SLURM_JOB_ID"] == job
            and head["objective_value"] == source["summary"]["objective"]
            and source["summary"]["independent_validation"] == "accepted",
            key,
        )
        decisions[key] = head["warehouse_decisions"]
        must(len(decisions[key]) == population, key)
        must(
            sum(
                d["is_candidate"] and d["candidate_capacity"] > CAPACITY_TOL for d in decisions[key]
            )
            == source["warehouse"]["physically_installed"],
            key,
        )
        record = reconciliation(
            key,
            job,
            head["cost_breakdown"],
            source["expected_costs_BRL"],
            source["summary"],
            "accepted",
            "mvp3_sto_scale_synthesis_20261207.json",
        )
        record.update(
            {
                "archive_sha256": digest,
                "source_sha256": req["source_sha256"],
                "input_sha256": req["effective_input_sha256"],
            }
        )
        economics.append(record)
    voi = check_value_information(args.s6, args.archives, native, scale, economics)
    repetition = read_json(args.replication)
    archive = args.archives / repetition["archive"]
    digest = sha(archive)
    must(digest == repetition["archive_sha256"], "Replication archive digest")
    req, head = archive_header(archive)
    termination = repetition["resource_summary"]["native_termination"]
    key, job = "sto/P0/K2", str(repetition["job"])
    incumbent, bound = float(termination["incumbent"]), float(termination["bound"])
    must(
        str(req["allocation"]["SLURM_JOB_ID"]) == job
        and head["objective_value"] == incumbent == native[key]["incumbent_BRL"]
        and bound == native[key]["bound_BRL"]
        and repetition["independent_validation"] == "accepted",
        "Replication covers same result",
    )
    record = reconciliation(
        key,
        job,
        head["cost_breakdown"],
        head["cost_breakdown"],
        {
            "mode": "sto",
            "status": repetition["native_status"],
            "common_relative_gap": head["mip_gap"],
            "objective": incumbent,
            "objective_bound": bound,
        },
        "accepted",
        "Instrumented replication, native objective and component sum",
    )
    record.update(
        {
            "archive_sha256": digest,
            "source_sha256": repetition["replication"]["replication_source_sha256"],
            "input_sha256": repetition["replication"]["effective_input_sha256"],
        }
    )
    economics.append(record)
    horizon = read_csv(a1 / "A1_horizon_product_scenario.csv")
    coordinates = read_csv(a1 / "A5_coordinates_intervals.csv")
    for r in coordinates:
        key = r["case"]
        economic = native[key]
        must(isclose(economic["economic"], float(r["economic_cost_BRL"]), abs_tol=0.01), key)
        physical = {
            "domestic": "expected_positive_unmet_t",
            "static": "expected_static_quantity",
            "reception": "expected_reception_quantity",
            "shipping": "expected_shipping_quantity",
        }
        for (kind, field), component in zip(physical.items(), PENALTIES, strict=True):
            must(
                isclose(
                    float(r[field]) * RATES[kind],
                    economic["reconstructed_components_BRL"][component],
                    abs_tol=1.0,
                    rel_tol=1e-8,
                ),
                (key, kind),
            )
    monthly = read_csv(a1 / "A2_monthly_product_scenario.csv")
    audit_result = {
        "source": {
            "input_manifest_sha256": manifest,
            "archive_sha256": digests,
            "a1_a5_manifest_sha256": sha(a1 / "manifest.json"),
        },
        "audit_candidates": audit,
        "economics": economics,
        "scale_decisions": decisions,
        "value_of_information": voi,
        "coverage": {
            "h215_horizon_rows": len(horizon),
            "h215_month_rows": len(monthly),
            "native_objectives_reconciled": len(economics),
        },
        "optimizer_calls": 0,
    }
    args.output.write_text(
        json.dumps(audit_result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(
        json.dumps(
            {
                **audit_result["coverage"],
                "audit_candidates": audit,
                "voi_intervals": voi["metrics_BRL"],
            },
            ensure_ascii=False,
        )
    )


if __name__ == "__main__":
    main()
