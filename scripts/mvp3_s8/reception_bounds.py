"""Offline necessary reception conditions, using only existing frozen warehouse-only cases."""

import argparse
import csv
import hashlib
import io
import json
import zipfile
from collections import defaultdict
from itertools import combinations
from math import fsum, isclose
from pathlib import Path

BUNDLE_PREFIX = "inputs/normalized-v2/"
SIZES = ("215", "300", "400", "500")


def load_inputs(path):
    with zipfile.ZipFile(path) as bundle:
        manifest = bundle.read(BUNDLE_PREFIX + "manifest.json")
        assert (
            hashlib.sha256(manifest).hexdigest()
            == "4889bfee9928c86d91319edbbfca46c6be847f45898cae40f62f9b17c3861354"
        )
        member_hashes = json.loads(manifest)["files"]

        def member(name):
            raw = bundle.read(BUNDLE_PREFIX + name)
            assert hashlib.sha256(raw).hexdigest() == member_hashes[name]
            return raw

        def rows(name):
            yield from csv.DictReader(
                io.TextIOWrapper(io.BytesIO(member(name)), encoding="utf-8-sig")
            )

        configs = json.loads(member("configs.json"))
        nodes = json.loads(member("nodes.json"))
        fields = defaultdict(lambda: defaultdict(dict))
        sets = defaultdict(lambda: defaultdict(set))
        arcs = defaultdict(lambda: defaultdict(set))
        for row in rows("sets.csv"):
            if row["mode"] == "sto":
                sets[row["population"]][row["field"]].add(row["value"])
        for row in rows("parameters.csv"):
            if row["mode"] == "sto" and row["field"] in {
                "reception_capacity",
                "max_candidate_capacity",
                "max_expand_capacity",
                "max_bulk_capacity",
                "supply_s",
                "scenario_prob",
            }:
                value = json.loads(row["key_json"])
                key = tuple(value) if isinstance(value, list) else (value,)
                fields[row["population"]][row["field"]][key] = float(row["value"])
        for r in rows("arcs.csv"):
            if r["arc_active"] == "1" and r["arc_family"] == "OW":
                arcs[r["population"]][r["origin_id"], r["product"]].add(r["destination_id"])
    return configs, nodes, fields, sets, arcs


def screen(h, inputs):
    configs, nodes, fields, sets, arcs = inputs
    data, members = fields[h], sets[h]
    cfg = configs[h + ":sto"]
    assert cfg["allow_capacity_expansion"] and cfg["allow_bulkification"]
    assert (
        not cfg["use_direct_origin_customer"] and cfg["capacity_coupling_policy"] == "daily_factors"
    )
    assert cfg["days_per_period"] == 30 and not cfg["days_per_period_by_period"]
    assert data["supply_s"] == fields["215"]["supply_s"]
    assert len(data["scenario_prob"]) == 9 and all(
        isclose(p, 1 / 9) for p in data["scenario_prob"].values()
    )
    assert len(members["warehouses"]) == int(h)
    assert sum(map(len, arcs[h].values())) == int(h) * 74 // 5
    ceilings = {}
    for w in members["warehouses"]:

        def val(field, w=w):
            return data[field].get((w,), 0)

        install = val("max_candidate_capacity") if w in members["candidate_warehouses"] else 0
        bulk = val("max_bulk_capacity") if w in members["bulk_eligible_warehouses"] else 0
        ceilings[w] = 30 * (
            val("reception_capacity")
            + cfg["candidate_reception_daily_factor"] * install
            + max(
                cfg["expansion_reception_daily_factor"] * val("max_expand_capacity"),
                cfg["bulkification_reception_daily_factor"] * bulk,
            )
        )
    assert sum(ceilings.values()) > 1000000
    # Compare groups of whole origins. Take the union over both products, including
    # any temporarily inactive product. This can only overstate available capacity.
    reach = defaultdict(set)
    for (o, _), destinations in arcs[h].items():
        reach[o].update(destinations)
    supply = defaultdict(lambda: defaultdict(float))
    for (s, o, _product, t), amount in data["supply_s"].items():
        if amount > 0:
            supply[s, t][o] += amount
    assert len(supply) == 540
    capacities = {}

    def capacity(group):
        if group not in capacities:
            dest = set().union(*(reach[o] for o in group))
            capacities[group] = (fsum(ceilings[w] for w in dest), len(dest))
        return capacities[group]

    results = []
    same_supply = {}
    for (s, t), vol in sorted(supply.items()):
        signature = tuple(sorted(vol.items()))
        if signature not in same_supply:
            ordered = sorted(vol, key=lambda o: (-vol[o], o))
            tests = [(o,) for o in ordered]
            for n in (2, 3, 4):
                tests.extend(combinations(sorted(vol), n))
            tests.extend(tuple(sorted(ordered[:i])) for i in range(3, len(vol) + 1))

            def gap(group, vol=vol):
                return fsum(vol[o] for o in group) - capacity(group)[0]

            best = max(tests, key=gap)
            same_supply[signature] = dict(
                origins=best,
                required=fsum(vol[o] for o in best),
                ceiling=capacity(best)[0],
                sites=capacity(best)[1],
                lower=max(0, gap(best)),
                single=max(0, max(gap((o,)) for o in vol)),
                single_origin=max(ordered, key=lambda o: gap((o,))),
                pair_go_mt=max(
                    0,
                    vol.get("Rio Verde - GO", 0)
                    + vol.get("Sorriso - MT", 0)
                    - capacity(("Rio Verde - GO", "Sorriso - MT"))[0],
                ),
                total=max(0, gap(tuple(sorted(vol)))),
            )
        results.append(dict(h=h, scenario=s, month=t, **same_supply[signature]))
    peak = max(results, key=lambda r: r["lower"])
    expected = fsum(r["lower"] * data["scenario_prob"][r["scenario"],] for r in results)
    assert expected > 0
    if h == "500":
        assert isclose(max(r["single"] for r in results), 523142.51705, abs_tol=0.01)
    print(h, peak, expected, flush=True)
    pair = ["Rio Verde - GO", "Sorriso - MT"]
    region = (*pair, "Pimenteiras do Oeste - RO")
    regional_capacity, n_sites = capacity(region)
    geography = set().union(*(reach[o] for o in region))
    for r in results:
        volume = supply[r["scenario"], r["month"]]
        r["regional_supply"] = fsum(volume.get(o, 0) for o in region)
        r["regional_lower"] = max(0, r["regional_supply"] - regional_capacity)
        assert r["regional_lower"] <= r["lower"] + 1e-5
    return dict(
        peak=peak,
        expected=expected,
        positive=sum(r["lower"] > 1e-5 for r in results),
        pair_ceiling=capacity(tuple(pair)),
        pair_shared=len(reach[pair[0]] & reach[pair[1]]),
        region=region,
        regional_capacity=regional_capacity,
        regional_sites=n_sites,
        access={w: sum(w in reach[o] for o in region) for w in sorted(geography)},
        local_capacity={w: ceilings[w] for w in sorted(geography)},
        monthly=results,
        origin_coords={
            o: [nodes[h + ":sto"][o]["longitude"], nodes[h + ":sto"][o]["latitude"]] for o in reach
        },
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("bundle", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    inputs = load_inputs(args.bundle)
    result = {h: screen(h, inputs) for h in SIZES}
    with args.output.open("x", encoding="utf-8") as stream:
        json.dump(result, stream, ensure_ascii=False)


if __name__ == "__main__":
    main()
