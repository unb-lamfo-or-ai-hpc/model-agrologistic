"""Produce monthly and warehouse accounts from the three accepted scale vectors."""

import argparse
import csv
import io
import json
import sys
import zipfile
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from math import fsum, isclose
from pathlib import Path

from audit_mvp3_outputs import archive_header, must, read_json, sha


def read_inputs(bundle, population):
    """Read the normalized supply, demand, opening stocks and customer registry."""
    with zipfile.ZipFile(bundle) as z:

        def read(name):
            return csv.DictReader(
                io.TextIOWrapper(z.open(f"inputs/normalized-v2/{name}.csv"), encoding="utf-8")
            )

        prefix = str(population)
        sets = defaultdict(set)
        for r in read("sets"):
            if r["population"] == prefix and r["mode"] == "sto":
                sets[r["field"]].add(r["value"])
        inputs = defaultdict(list)
        for r in read("parameters"):
            if r["population"] != prefix or r["mode"] != "sto":
                continue
            field = r["field"]
            if field in ("supply_s", "demand_dom_s"):
                scenario, _, product, period = json.loads(r["key_json"])
                inputs[scenario, product, period, field].append(float(r["value"]))
            elif field == "initial_inventory":
                _, product = json.loads(r["key_json"])
                inputs[product].append(float(r["value"]))
    return sets, inputs


def harvest(repo, bundle, archive_dir, population, summary, expected_sha):
    sys.path.insert(0, str(repo / "scripts"))
    from synthesize_mvp3_a1_a5 import VectorReader

    job = str(summary["job"])
    (archive,) = archive_dir.glob(f"*h{population}-P0-sto-K4-*-{job}.tgz")
    must(sha(archive) == expected_sha, (population, "archived vector identity"))
    sets, inputs = read_inputs(bundle, population)
    counts = Counter()
    totals, use, monthly_slack = (defaultdict(list), defaultdict(list), defaultdict(list))

    def scan(stream, header):
        reader = VectorReader(stream)
        for family in ("flows", "inventories", "unmet_demand", "emergency_capacity"):
            for row in reader.records(family, counts):
                s, t, v = row["scenario"], row["period"], row["value"]
                if family == "emergency_capacity":
                    k, w = row["capacity_type"], row["warehouse"]
                    monthly_slack[s, t, k].append(v)
                    use[w, k].append(v)
                    continue
                p = row["product"]
                if family == "flows":
                    k = row["route_type"]
                    totals[s, p, t, k].append(v)
                    if k in ("DC", "OC"):
                        customer = row["customer"]
                        must(
                            customer in sets["domestic_customers"]
                            or customer in sets["export_customers"],
                            customer,
                        )
                        purpose = "served" if customer in sets["domestic_customers"] else "export"
                        totals[s, p, t, purpose].append(v)
                    if k in ("OD", "DD"):
                        w = row["warehouse"] if k == "OD" else row["warehouse_to"]
                        use[w, "inbound"].append(v)
                    if k in ("DC", "DD"):
                        w = row["warehouse"] if k == "DC" else row["warehouse_from"]
                        use[w, "outbound"].append(v)
                elif family == "inventories":
                    totals[s, p, t, "stock"].append(v)
                    use[row["warehouse"], "stock"].append(v)
                else:
                    totals[s, p, t, "unmet"].append(v)
                    if v > 0:
                        monthly_slack[s, t, "domestic"].append(v)

    archive_header(archive, scan)
    monthly = []
    for s in sorted(sets["scenarios"]):
        for p in sorted(sets["products"]):
            previous = fsum(inputs[p])
            for t in sorted(sets["periods"]):
                supply = fsum(inputs[s, p, t, "supply_s"])
                demand = fsum(inputs[s, p, t, "demand_dom_s"])
                row = {
                    k + "_t": fsum(totals[s, p, t, k])
                    for k in ("served", "export", "stock", "unmet", "OD", "DC", "DD", "OC")
                }
                mass = fsum((supply, previous, -row["served_t"], -row["export_t"], -row["stock_t"]))
                domestic = fsum((demand, -row["served_t"], -row["unmet_t"]))
                must(
                    abs(mass) < 0.01 and abs(domestic) < 0.01, (population, s, p, t, mass, domestic)
                )
                monthly.append(
                    {
                        "scenario": s,
                        "product": p,
                        "period": t,
                        "supply_t": supply,
                        "demand_t": demand,
                        "begin_stock_t": previous,
                        **row,
                        "mass_residual_t": mass,
                        "domestic_residual_t": domestic,
                    }
                )
                previous = row["stock_t"]
    for s in summary["service_by_scenario"]:
        group = [r for r in monthly if r["scenario"] == s["scenario"]]
        for key, observed in (("demand_t", s["input_demand_tons"]), ("served_t", s["served_tons"])):
            must(
                isclose(fsum(r[key] for r in group), observed, abs_tol=0.001),
                (population, s["scenario"], key),
            )
    for scenario, families in summary["penalties_by_scenario"]["scenario_totals"].items():
        for family, values in families.items():
            observed = fsum(
                fsum(v) for (s, _, k), v in monthly_slack.items() if s == scenario and k == family
            )
            must(
                isclose(observed, values["declared"], abs_tol=1e-5),
                (population, scenario, family, observed),
            )
    must(len(monthly) == 1080, (population, "missing monthly rows"))
    return str(population), {
        "monthly": monthly,
        "vectors_read": dict(counts),
        "warehouse_expected_horizon": [
            [w, kind, fsum(v) / len(sets["scenarios"])] for (w, kind), v in sorted(use.items())
        ],
        "nonzero_penalties": [[s, t, k, fsum(v)] for (s, t, k), v in monthly_slack.items()],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=Path.cwd())
    parser.add_argument("--archives", type=Path, required=True)
    parser.add_argument("--bundle", type=Path, required=True)
    parser.add_argument("--audit", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    source = read_json(args.repo / "docs/evidence/mvp3_sto_scale_synthesis_20261207.json")
    audit = read_json(args.audit)
    with ProcessPoolExecutor(max_workers=3) as executor:
        futures = [
            executor.submit(
                harvest,
                args.repo,
                args.bundle,
                args.archives,
                size,
                source["cases"][str(size)],
                audit["source"]["archive_sha256"][f"h{size}/sto/P0/K4"],
            )
            for size in (300, 400, 500)
        ]
        result = dict(f.result() for f in futures)
    args.output.write_text(json.dumps(result, ensure_ascii=False) + "\n", encoding="utf-8")
    print({k: {"months": len(v["monthly"]), **v["vectors_read"]} for k, v in result.items()})


if __name__ == "__main__":
    main()
