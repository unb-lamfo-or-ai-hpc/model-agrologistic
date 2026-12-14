"""Build typed, reviewable tables from the archived MVP3 outputs."""

import argparse
import json
from collections import defaultdict
from math import fsum
from pathlib import Path

from audit_mvp3_outputs import (
    CAPACITY_TOL,
    INVESTMENT,
    PENALTIES,
    RATES,
    TRANSPORT,
    frozen_parameters,
    must,
    read_csv,
    read_json,
)

A1 = "A1_horizon_product_scenario.csv"
A2 = "A2_monthly_product_scenario.csv"
A3 = "A3_cost_components.csv"
A3Q = "A3_physical_penalties_scenario_month.csv"
A4 = "A4_warehouse_investment_use.csv"
A5 = "A5_coordinates_intervals.csv"
SCALE = "mvp3_sto_scale_synthesis_20261207.json"
RESOURCE = "h215_run_resources.csv"
REFERENCE = "Normalized v2 parameters and archived scale vectors"
GIB = 1024**3


def scalar(value):
    if value is None or value == "":
        return None
    return float(value)


def integers(value):
    return None if value in ("", None) else int(value)


def optional_threads(value):
    if not value:
        return None
    if isinstance(value, str):
        value = json.loads(value)
    return value[0] if len(value) == 1 else ", ".join(map(str, value)) or None


def seconds(value):
    parts = [float(p) for p in value.split(":")]
    return fsum(n * 60**i for i, n in enumerate(reversed(parts)))


def bounded_counts(warehouse, size):
    must(len({r["warehouse"] for r in warehouse}) == len(warehouse) == size, "Warehouse keys")


def case_amount(sheet, column, row, case_count):
    last_row = case_count + 6
    return (
        f"=SUMIFS('{sheet}'!${column}$7:${column}${last_row},"
        f"'{sheet}'!$B$7:$B${last_row},B{row},'{sheet}'!$C$7:$C${last_row},C{row})"
    )


def make_tables(args):
    evidence = args.repo / "docs/evidence"
    accounts = evidence / "mvp3_a1_a5_20261203"
    a = read_json(args.audit)
    scaled = read_json(args.scale)
    scale = read_json(evidence / SCALE)["cases"]
    rep = read_json(args.replication)
    parameters, bundle_hash = frozen_parameters(args.bundle)
    must(a["source"]["input_manifest_sha256"] == bundle_hash, "Wrong audit and bundle combination")
    tabs = {}

    def tab(name, title, description, fields, rows, sources):
        tabs[name] = {
            "title": title,
            "description": description,
            "headings": fields.split("|"),
            "rows": rows,
            "sources": sources,
        }

    rows = read_csv(args.catalog)
    rows.append(
        {
            "cohort": "h215_telemetry_replication",
            "population": "215",
            "case": "sto/P0/K2",
            "mode": "sto",
            "profile": "P0",
            "K": "2",
            "alpha_fraction": "",
            "beta_fraction": "",
            "scenario": "",
            "disposition": "accepted_replication",
            "job": str(rep["job"]),
            "source_case": "",
            "evidence_file": rep["archive"],
        }
    )
    for population, job in ((300, 2316792), (400, 2316793), (500, 2316794)):
        rows.append(
            {
                "cohort": "sto_scale_v1",
                "population": str(population),
                "case": f"h{population}/sto/P0/K4",
                "mode": "sto",
                "profile": "P0",
                "K": "4",
                "alpha_fraction": "",
                "beta_fraction": "",
                "scenario": "",
                "disposition": "failed_before_solver",
                "job": str(job),
                "source_case": "",
                "evidence_file": "Scale v1 Slurm batch receipts",
            }
        )
    keyed = {(r["case"], r["job"]): r for r in rows}
    must(len(keyed) == len(rows), "Duplicate experimental key")
    by_case = {r["case"]: r for r in rows if r["disposition"] == "accepted"}
    by_job = {(r["case"], r["job"]): r for r in a["economics"]}
    hashes = {**a["source"]["archive_sha256"], **a["value_of_information"]["new_archive_digests"]}
    tab(
        "Experiment Register",
        "Recorded experiments and certified reuse",
        "Case and job identify an attempt. A reused row points to the original case and "
        "job. Blank α or β means that the control was absent.",
        "Case|Job|Cohort|Population|Mode|Profile|K|α fraction|β fraction|Scenario|"
        "Disposition|Original case|Gurobi release|Archive SHA-256|Source SHA-256|Input "
        "identity SHA-256|Evidence",
        [
            [
                r["case"],
                r["job"],
                r["cohort"],
                int(r["population"]),
                r["mode"].upper(),
                r["profile"],
                int(r["K"]),
                scalar(r["alpha_fraction"]),
                scalar(r["beta_fraction"]),
                r["scenario"] or None,
                r["disposition"],
                r["source_case"] or None,
                "14.0.0" if r["disposition"] != "failed_before_solver" else None,
                (
                    by_job.get((r["case"], r["job"]), {}).get("archive_sha256")
                    or (
                        hashes.get(r["source_case"] or r["case"])
                        if r["disposition"] in ("accepted", "reused")
                        else None
                    )
                ),
                by_job.get((r["case"], r["job"]), {}).get("source_sha256"),
                by_job.get((r["case"], r["job"]), {}).get("input_sha256"),
                r["evidence_file"],
            ]
            for r in rows
        ],
        "Case-control catalog, frozen receipts and the two scale chains",
    )

    def model_key(case):
        return [case, by_case[case]["job"]]

    invest, transport, objective, costs = [], [], [], []
    for ix, row in enumerate(a["economics"], start=7):
        identity = [row["case"], row["job"]]
        amount = row["reconstructed_components_BRL"]
        invest.append(
            [*identity, *(amount[k] for k in INVESTMENT), {"formula": f"=SUM(D{ix}:I{ix})"}]
        )
        transport.append(
            [*identity, *(amount[k] for k in TRANSPORT), {"formula": f"=SUM(D{ix}:G{ix})"}]
        )
        objective.append(
            [
                *identity,
                row["solver_status"],
                row["validation"],
                {"formula": case_amount("Investment Costs", "J", ix, len(a["economics"]))},
                {"formula": case_amount("Transportation Costs", "H", ix, len(a["economics"]))},
                amount["storage"],
                {"formula": f"=SUM(F{ix}:H{ix})"},
                *(amount[k] for k in PENALTIES),
                {"formula": f"=SUM(I{ix}:M{ix})"},
                row["incumbent_BRL"],
                row["bound_BRL"],
                row["gap_fraction"],
                {"formula": f"=N{ix}-O{ix}"},
                row["tolerance_BRL"],
                {"formula": f'=IF(ABS(R{ix})<=S{ix},"Reconciled","Review residual")'},
                row["native_component_residual_BRL"],
                row["source"],
            ]
        )
        costs.extend([*identity, k, n, amount[k]] for k, n in row["native_components_BRL"].items())
    tab(
        "Objective Function",
        "Economic and penalized objectives",
        "Investment is charged once. STO operation and slack costs are probability "
        "weighted. Residuals compare the component sum with the archived incumbent.",
        "Case|Job|Native status|Validation|Investment (BRL)|Transport (BRL)|Storage "
        "(BRL)|Economic cost (BRL)|Domestic shortage (BRL)|Static excess (BRL)|"
        "Receiving excess (BRL)|Shipping excess (BRL)|Component sum (BRL)|Native "
        "incumbent (BRL)|Native lower bound (BRL)|MIP gap fraction|Residual (BRL)|"
        "Tolerance (BRL)|Check|Native sum residual (BRL)|Source",
        objective,
        "Offline objective audit and original return summaries",
    )
    tab(
        "Transportation Costs",
        "Transport and receiving charges by arc family",
        "OD = origin to warehouse. DC = warehouse to customer. DD = warehouse to "
        "warehouse. OC = origin to customer. Receiving handling is included in OD and "
        "DD.",
        "Case|Job|OD (BRL)|DC (BRL)|DD (BRL)|OC (BRL)|Total (BRL)",
        transport,
        "Original native costs and independent validation",
    )
    tab(
        "Investment Costs",
        "Opening, expansion and bulk conversion costs",
        "Fixed actions and variable tonnes appear separately. The model charges a "
        "single investment total. Capacity-linked throughput reappears only as a "
        "physical measure.",
        "Case|Job|Fixed opening (BRL)|Candidate installation (BRL)|Fixed expansion "
        "(BRL)|Variable expansion (BRL)|Fixed bulk conversion (BRL)|Variable bulk "
        "conversion (BRL)|Total (BRL)",
        invest,
        "Original native costs and independent validation",
    )
    tab(
        "Cost Components",
        "Native and reconciled objective terms",
        "One row per cost term and attempt. The reconciliation source is stated beside "
        "the objective. Native-only rows check arithmetic.",
        "Case|Job|Objective term|Native amount (BRL)|Reconciled amount (BRL)",
        costs,
        f"{A3}, {SCALE} and archived S6 and replication headers",
    )

    warehouses = defaultdict(list)
    for r in read_csv(accounts / A4):
        warehouses[r["case"]].append(
            {
                **r,
                "is_candidate": r["is_candidate"] == "True",
                "is_existing": r["is_existing"] == "True",
                **{
                    k: scalar(r[k])
                    for k in (
                        "open",
                        "expand",
                        "bulkify",
                        "candidate_capacity",
                        "expansion_capacity",
                        "bulk_capacity",
                        "stock_exposure_expected",
                        "inbound_expected",
                        "outbound_expected",
                        "static_expected",
                        "reception_expected",
                        "shipping_expected",
                    )
                },
            }
        )
    for key, decisions in a["scale_decisions"].items():
        population = key.split("/", 1)[0][1:]
        operating = {
            (warehouse, name): value
            for warehouse, name, value in scaled[population]["warehouse_expected_horizon"]
        }
        warehouses[key] = [
            {
                **d,
                **{
                    f"{k}_expected": operating.get((d["warehouse"], kind), 0.0)
                    for k, kind in (
                        ("stock_exposure", "stock"),
                        ("inbound", "inbound"),
                        ("outbound", "outbound"),
                        ("static", "static"),
                        ("reception", "reception"),
                        ("shipping", "shipping"),
                    )
                },
            }
            for d in decisions
        ]
    audited_ids = {r["warehouse"] for r in a["audit_candidates"]["rows"]}
    static, receive, ship, hubs = [], [], [], []
    for case, items in warehouses.items():
        c = by_case[case]
        pop, mode, K = int(c["population"]), c["mode"], int(c["K"])
        bounded_counts(items, pop)
        for d in items:
            w = d["warehouse"]
            key = [*model_key(case), w]
            opening = d["open"]
            candidate, expanded, bulk = (
                d[k] for k in ("candidate_capacity", "expansion_capacity", "bulk_capacity")
            )
            audited_zero = case == "det/P0/K4" and w in audited_ids

            def input_value(field, warehouse=w, current_population=pop, current_mode=mode):
                return parameters[current_population, current_mode, field].get(warehouse, 0.0)

            def observed(field, decision=d, reviewed_zero=audited_zero):
                return 0.0 if reviewed_zero else decision[field + "_expected"]

            base = input_value("static_capacity")
            effective = fsum((base, candidate, expanded))
            criterion = (
                (
                    "Installed"
                    if candidate > CAPACITY_TOL
                    else "Opened without installation"
                    if opening > 0.5
                    else "Closed"
                )
                if d["is_candidate"]
                else "Existing warehouse"
            )
            detail = (
                "Original DET vector audit"
                if audited_zero
                else ("A4 reconstruction" if pop == 215 else "Archived scale vector")
            )
            hubs.append(
                [
                    *key,
                    criterion,
                    opening,
                    candidate,
                    d["expand"],
                    expanded,
                    d["bulkify"],
                    bulk,
                    K * input_value("max_candidate_capacity"),
                    K * input_value("max_expand_capacity"),
                    input_value("max_bulk_capacity"),
                    detail,
                ]
            )
            static.append(
                [
                    *key,
                    base,
                    candidate,
                    expanded,
                    effective,
                    observed("stock_exposure"),
                    observed("static"),
                    detail,
                ]
            )
            for tab_rows, f, measured, slack in (
                (receive, "reception_capacity", "inbound", "reception"),
                (ship, "shipping_capacity", "outbound", "shipping"),
            ):
                original = input_value(f)
                daily = fsum((original, 0.2 * candidate, 0.2 * expanded, bulk))
                tab_rows.append(
                    [
                        *key,
                        original,
                        0.2 * candidate,
                        0.2 * expanded,
                        bulk,
                        daily,
                        30,
                        daily * 30,
                        observed(measured),
                        observed(slack),
                        detail,
                    ]
                )
    tab(
        "Hub Decisions",
        "Warehouse actions and physically installed candidates",
        "An installed candidate has capacity above the frozen numerical tolerance. The "
        "K input changes the candidate/expansion ceilings. Bulk conversion keeps its "
        "baseline ceiling.",
        "Case|Job|Warehouse ID|Physical status|Open flag|Candidate installation (t)|"
        "Expand flag|Expansion (t)|Bulk conversion flag|Bulk conversion (t)|Effective "
        "candidate ceiling (t)|Effective expansion ceiling (t)|Bulk conversion ceiling "
        "(t)|Evidence",
        hubs,
        f"{A4}, {REFERENCE}",
    )
    tab(
        "Static Capacity",
        "Static capacity and inventory exposure",
        "Regular capacity applies per period. Exposure and declared excess sum over "
        "months and are averaged over scenarios. Some zero-activity h215 warehouse "
        "combinations have no A4 operating entry.",
        "Case|Job|Warehouse ID|Initial capacity (t)|Candidate installation (t)|"
        "Expansion (t)|Regular capacity (t)|Expected stock exposure (t-period)|Expected "
        "declared excess (t-period)|Evidence",
        static,
        f"{A4}, {REFERENCE}",
    )
    for name, title, content in (
        ("Receiving Capacity", "Warehouse receiving capacity", receive),
        ("Shipping Capacity", "Warehouse shipping capacity", ship),
    ):
        tab(
            name,
            title,
            "Daily regular rate includes 0.2 per candidate/expansion tonne and 1.0 per "
            "bulk-conversion tonne. The limit uses 30 operating days. Expected activity "
            "covers the 60-month horizon.",
            "Case|Job|Warehouse ID|Initial rate (t/day)|Candidate increment (t/day)|"
            "Expansion increment (t/day)|Bulk increment (t/day)|Regular rate (t/day)|Days "
            "per period|Regular period limit (t)|Expected horizon throughput (t)|Expected "
            "horizon excess (t)|Evidence",
            content,
            f"{A4}, {REFERENCE}",
        )
    tab(
        "Candidate Opening Audit",
        "DET/P0/K4 candidates opened without capacity",
        "The four candidates have no recorded activity or objective cost. Their "
        "positive investment ceilings leave zero installation feasible.",
        "Case|Job|Warehouse ID|Open flag|Installed (t)|Regular static (t)|Initial stock "
        "(t)|Final stock (t)|Peak stock (t)|Regular receiving (t/day)|Regular shipping "
        "(t/day)|Received (t)|Shipped (t)|Static excess (t-period)|Receiving excess (t)|"
        "Shipping excess (t)|Fixed opening (BRL)|Variable capacity (BRL/t)|Cost "
        "contribution (BRL)|K4 ceiling (t)|Nonzero activity rows",
        [[*model_key("det/P0/K4"), *r.values()] for r in a["audit_candidates"]["rows"]],
        "NPAD job 2305484 dense vector and the normalized v2 coefficients",
    )

    chronological = defaultdict(list)
    for row in read_csv(accounts / A2):
        chronological[row["case"]].append(
            {k: scalar(v) if k.endswith("_t") else v for k, v in row.items()}
        )
    for p, detail in scaled.items():
        chronological[f"h{p}/sto/P0/K4"] = detail["monthly"]
    demand, exports, stock, mass, service = [], [], [], [], []
    for case, items in chronological.items():
        horizon = defaultdict(list)
        for r in items:
            s, p, t = (r[k] for k in ("scenario", "product", "period"))
            key = [*model_key(case), s, p, t]
            demand.append(
                [*key, r["demand_t"], r["served_t"], r["unmet_t"], r["domestic_residual_t"]]
            )
            exports.append([*key, r["export_t"], r["OD_t"], r["DC_t"], r["DD_t"], r["OC_t"]])
            stock.append([*key, r["begin_stock_t"], r["stock_t"]])
            mass.append(
                [
                    *key,
                    r["supply_t"],
                    r["begin_stock_t"],
                    r["served_t"],
                    r["export_t"],
                    r["stock_t"],
                    r["mass_residual_t"],
                ]
            )
            horizon[s, p].append(r)
        must(
            len({tuple([r["scenario"], r["product"], r["period"]]) for r in items}) == len(items),
            (case, "monthly key"),
        )
        for (s, p), rr in horizon.items():
            rr.sort(key=lambda r: r["period"])
            dt, st, ut, ex = (
                fsum(r[k] for r in rr) for k in ("demand_t", "served_t", "unmet_t", "export_t")
            )
            service.append(
                [*model_key(case), s, p, len(rr), dt, st, ut, ex, st / dt if dt else None]
            )
    descriptors = [
        (
            "Domestic Demand",
            "Domestic demand and deliveries",
            "Demand, delivered tonnes and declared shortage by month. The balance residual "
            "checks their agreement.",
            "Demand (t)|Delivered (t)|Declared shortage (t)|Balance residual (t)",
            demand,
        ),
        (
            "Exports",
            "Exports and movement by arc family",
            "Export is a subset of deliveries to customers. Arc totals count movements and "
            "can include repeated handling of the same tonnes.",
            "Exports (t)|OD flow (t)|DC flow (t)|DD flow (t)|OC flow (t)",
            exports,
        ),
        (
            "Monthly Stocks",
            "Monthly inventory carryover",
            "The first opening stock uses the frozen inputs. Each later opening stock is "
            "the prior month’s closing inventory.",
            "Opening stock (t)|Closing stock (t)",
            stock,
        ),
        (
            "Mass Balance",
            "Monthly commodity balance",
            "The residual compares supply and opening stock with domestic deliveries, "
            "exports and closing stock. Internal movements cancel at network level.",
            "Supply (t)|Opening stock (t)|Domestic deliveries (t)|Exports (t)|Closing stock "
            "(t)|Residual (t)",
            mass,
        ),
    ]
    for name, title, desc, fields, records in descriptors:
        tab(
            name,
            title,
            desc,
            "Case|Job|Scenario|Product|Month|" + fields,
            records,
            f"{A2} and original h300–h500 scale vectors",
        )
    tab(
        "Horizon Service",
        "Product and scenario results over the full horizon",
        "Service equals deliveries divided by demand over 60 months. Compare β against "
        "the lowest product/scenario service.",
        "Case|Job|Scenario|Product|Months|Demand (t)|Delivered (t)|Declared shortage "
        "(t)|Exported (t)|Service fraction",
        service,
        f"{A1}, monthly accounts and scale vector checks",
    )

    physical = []
    penalty_horizon = defaultdict(list)
    for r in read_csv(accounts / A3Q):
        kind = "domestic" if r["kind"] in ("unmet", "domestic") else r["kind"]
        physical.append(
            [
                *model_key(r["case"]),
                r["scenario"],
                r["period"],
                kind,
                "t-period" if kind == "static" else "t",
                float(r["quantity"]),
                RATES[kind],
                (1.0 if r["mode"] == "det" else 1 / 9),
                A3Q,
            ]
        )
        penalty_horizon[r["case"], r["scenario"], kind].append(float(r["quantity"]))
    scenarios = set()
    for r in read_csv(accounts / A1):
        key = r["case"], r["scenario"]
        scenarios.add(key)
        penalty_horizon[(*key, "domestic")].append(float(r["positive_unmet_t"]))
    for case, scenario in sorted(scenarios):
        for kind, rate in RATES.items():
            physical.append(
                [
                    *model_key(case),
                    scenario,
                    None,
                    kind,
                    "t-period" if kind == "static" else "t",
                    fsum(penalty_horizon[case, scenario, kind]),
                    rate,
                    1.0 if by_case[case]["mode"] == "det" else 1 / 9,
                    "Horizon aggregate from A1 and A3",
                ]
            )
    for p, detail in scaled.items():
        case = f"h{p}/sto/P0/K4"
        for s, t, kind, quantity in detail["nonzero_penalties"]:
            physical.append(
                [
                    *model_key(case),
                    s,
                    t,
                    kind,
                    "t-period" if kind == "static" else "t",
                    quantity,
                    RATES[kind],
                    1 / 9,
                    "Archived scale vector",
                ]
            )
        for s, groups in scale[p]["penalties_by_scenario"]["scenario_totals"].items():
            for kind, item in groups.items():
                physical.append(
                    [
                        *model_key(case),
                        s,
                        None,
                        kind,
                        "t-period" if kind == "static" else "t",
                        item["declared"],
                        RATES[kind],
                        1 / 9,
                        "Scale horizon total",
                    ]
                )
    tab(
        "Penalties",
        "Declared physical quantities and penalty coefficients",
        "Scenario quantities are unweighted. Multiply a quantity by its coefficient and "
        "probability for its expected BRL contribution. Compare monthly rows and "
        "horizon totals separately.",
        "Case|Job|Scenario|Month|Penalty|Physical unit|Declared quantity|Rate (BRL per "
        "unit)|Scenario probability|Evidence",
        physical,
        f"{A3Q} and {SCALE}",
    )

    coords = read_csv(accounts / A5)
    tab(
        "Efficiency Coordinates",
        "Cost, service and capacity screening coordinates",
        "The numerical envelopes cover reconstruction consistency. Compare cases inside "
        "the same admissible menu and mode. Opening flags count recorded actions.",
        "Case|Job|Economic cost (BRL)|Capacity penalties (BRL)|Aggregate service "
        "fraction|Minimum service fraction|Service lower fraction|Service upper "
        "fraction|Economic lower (BRL)|Economic upper (BRL)|Capacity lower (BRL)|"
        "Capacity upper (BRL)|Candidate opening flags|Candidate capacity (t)",
        [
            [
                *model_key(r["case"]),
                *[
                    scalar(r[k])
                    for k in (
                        "economic_cost_BRL",
                        "capacity_penalty_BRL",
                        "aggregate_service_ratio",
                        "minimum_product_scenario_service_ratio",
                        "service_lower",
                        "service_upper",
                        "economic_lower",
                        "economic_upper",
                        "capacity_lower",
                        "capacity_upper",
                        "opened_candidates",
                        "candidate_capacity_t",
                    )
                ],
            ]
            for r in coords
        ],
        A5,
    )

    s6_bounds = read_csv(args.s6 / "limites-por-componente.csv")
    required_order = ["rp", "ev", "eev", *[f"ws-{i:02d}" for i in range(1, 10)]]
    must([r["case"] for r in s6_bounds] == required_order, "S6 worksheet order")
    s6 = [
        [
            r["case"],
            r["job"],
            r["scenario"] or None,
            scalar(r["probability"]),
            r["validation"],
            r["native_status"],
            float(r["gap_pct"]) / 100,
            float(r["lower_BRL"]),
            float(r["upper_BRL"]),
            r["evidence"],
        ]
        for r in s6_bounds
    ]
    s6.extend(
        [
            [
                "Expected WS",
                None,
                None,
                None,
                None,
                None,
                None,
                {"formula": "=SUMPRODUCT(E7:E18,I7:I18)"},
                {"formula": "=SUMPRODUCT(E7:E18,J7:J18)"},
                "Nine weighted WS cases",
            ],
            [
                "VSS",
                None,
                None,
                None,
                None,
                None,
                None,
                {"formula": '=SUMIF(B7:B18,"eev",I7:I18)-SUMIF(B7:B18,"rp",J7:J18)'},
                {"formula": '=SUMIF(B7:B18,"eev",J7:J18)-SUMIF(B7:B18,"rp",I7:I18)'},
                "EEV minus RP for the selected EV plan",
            ],
            [
                "EVPI",
                None,
                None,
                None,
                None,
                None,
                None,
                {"formula": '=SUMIF(B7:B18,"rp",I7:I18)-J19'},
                {"formula": '=SUMIF(B7:B18,"rp",J7:J18)-I19'},
                "RP minus expected WS",
            ],
        ]
    )
    tab(
        "Stochastic Analysis",
        "Stochastic solution and perfect information",
        "The bounds concern the penalized objective of h215/P0/K4. VSS = EEV − RP for "
        "the chosen EV plan. EVPI = RP − expected WS.",
        "Case|Job|Scenario|Probability|Validation|Native status|MIP gap fraction|Lower "
        "bound (BRL)|Upper bound (BRL)|Evidence or interpretation",
        s6,
        "S6 component bounds, EV plan identity and verified WS weights",
    )
    voi = a["value_of_information"]
    tab(
        "Stochastic Cost Contrast",
        "Physical and economic interpretation of RP and EEV",
        "The physical static excess and the artificial shortage/capacity coefficients "
        "explain why the penalized difference differs from the economic-cost change.",
        "Case|Job|Economic cost (BRL)|Penalized cost (BRL)|Expected shortage (t)|"
        "Expected static excess (t-period)|Expected receiving excess (t)|Expected "
        "shipping excess (t)",
        [
            [
                k,
                j,
                *[
                    voi[f"{k}_components"][field]
                    for field in (
                        "economic_cost",
                        "penalized_cost",
                        "expected_unmet_demand",
                        "expected_emergency_static_tonne_period",
                        "expected_emergency_reception_tonnes",
                        "expected_emergency_shipping_tonnes",
                    )
                ],
            ]
            for k, j in (("rp", "2307824"), ("eev", "2327765"))
        ],
        "S6 verified RP and EEV accounts",
    )

    add_resources(tab, args, evidence, scale, rep)

    guides = [
        [
            "Scope",
            "Chronological MVP3.0 evidence for h215, h300, h400 and h500, plus h215 "
            "value-of-information cases.",
        ],
        [
            "Start here",
            "Use Experiment Register to choose the case and attempt. Objective Function "
            "links investment and transport totals.",
        ],
        [
            "K",
            "Scales the candidate installation and existing warehouse expansion ceilings. "
            "Installed tonnes affect regular throughput through the model’s daily "
            "coefficients.",
        ],
        [
            "α and β",
            "α caps product/scenario export share. β sets a per-product/per-scenario "
            "domestic service floor. A blank control is absent.",
        ],
        [
            "Observation basis",
            "Blank measurements are unavailable or inapplicable. A numeric zero is an "
            "observed or derived zero on the listed basis.",
        ],
        [
            "Archive provenance",
            "The SHA-256 and source fields in Experiment Register identify the inputs and "
            "returns where available.",
        ],
        [
            "Shared results",
            "Reuse rows point to original cases. The instrumented K2 replication has its "
            "own job and solver measurements.",
        ],
        [
            "Concurrent threads",
            "Read declared solver threads, sampled thread activity and CPU equivalents in "
            "their own columns. Job allocation and Slurm step counts report scheduler scope.",
        ],
        [
            "Hardware groups",
            "Intel h215 and AMD h300–h500 have different processors and memory requests. "
            "Times describe the recorded environments.",
        ],
        ["Frozen input manifest SHA-256", bundle_hash],
        ["A1–A5 manifest SHA-256", a["source"]["a1_a5_manifest_sha256"]],
        ["EV plan SHA-256", voi["ev_plan_sha256"]],
    ]
    dictionary = [
        [name, spec["description"], len(spec["rows"]), spec["sources"]]
        for name, spec in tabs.items()
    ]
    tab(
        "Data Dictionary",
        "Contents, units and evidence",
        "The method and unit appear with each field. The row counts describe the frozen export.",
        "Worksheet|Granularity and interpretation|Data rows|Source",
        dictionary,
        "Workbook metadata",
    )
    tab(
        "README",
        "Agrologistic MVP3.0 outputs",
        "Chronological results and reproducible cost reconciliation. 14 December 2026.",
        "Topic|How to read the workbook",
        guides,
        "Frozen experimental sources",
    )
    return {
        n: tabs[n]
        for n in (
            "README",
            "Data Dictionary",
            *(n for n in tabs if n not in ("README", "Data Dictionary")),
        )
    }


def add_resources(tab, args, evidence, scale, rep):
    h215 = read_csv(evidence / "mvp3_resources_20261205" / RESOURCE)
    s6 = read_csv(args.s6 / "casos-locais.csv")
    phases, quality, runs = [], [], []
    for r in h215:
        key = [r["case"], r["job"]]
        runs.append(
            [
                *key,
                r["native_status"],
                r["slurm_node"],
                integers(r["slurm_allocation_cpus"]),
                None,
                None,
                r["slurm_requested_memory"],
                scalar(r["slurm_elapsed_s"]),
                scalar(r["slurm_step_MaxRSS_GiB"]),
                scalar(r["gurobi_peak_memory_decimal_GB"]),
                integers(r["gurobi_threads_up_to"]),
                integers(r["gurobi_barrier_threads"]),
                integers(r["gurobi_threads_final"]),
                None,
                None,
                None,
                None,
                integers(r["matrix_rows"]),
                integers(r["matrix_columns"]),
                integers(r["matrix_nonzeros"]),
                RESOURCE,
            ]
        )
        for k in (
            "input_load",
            "model_build",
            "presolve_reported",
            "root_reported",
            "optimization_wall",
            "optimization_native",
            "result_extraction",
            "validation_only",
            "export_only",
            "pre_native_s_includes_build",
            "post_native_to_collected_s_includes_extraction",
        ):
            column = k if "_s_includes" in k else k + "_s"
            v = scalar(r[column])
            if v is not None:
                phases.append([*key, k, v, *[None] * 8, "Archived timestamps or native log"])
        for tag, threshold in (("10", 0.1), ("05", 0.05), ("01", 0.01), ("001", 0.0001)):
            s = scalar(r[f"Q{tag}_observed_s"])
            quality.append([*key, threshold, s, None, r[f"Q{tag}_basis"] or "Unavailable"])

    def add_archived_phases(key, records):
        for r in records:
            rss = r.get("process_tree_rss_bytes", {}).get("sampled_max")
            cgroup = r.get("cgroup_current_bytes", {}).get("sampled_max")
            phases.append(
                [
                    *key,
                    r["phase"],
                    r.get("elapsed_seconds"),
                    rss / GIB if rss is not None else None,
                    cgroup / GIB if cgroup is not None else None,
                    r.get("root_native_threads", {}).get("sampled_max"),
                    None,
                    None,
                    r.get("samples"),
                    None,
                    r.get("largest_sample_interval_s"),
                    "Archived worker samples",
                ]
            )

    def add_gurobi(key, data, slurm, gb, matrix, logtools):
        step = next(r for r in slurm["rows"] if r["id"].endswith(".0"))
        root = slurm["rows"][0]
        rss = step["max_rss"]
        must(not rss or rss.endswith("K"), (key, "Slurm MaxRSS unit"))
        runs.append(
            [
                *key,
                slurm["root_state"],
                root["node"],
                int(root["allocated_cpus"]),
                int(step["allocated_cpus"]),
                32,
                root["requested_memory"],
                seconds(root["elapsed"]),
                int(rss[:-1]) / 1024**2 if rss else None,
                gb,
                optional_threads(data["header_ceiling"]),
                optional_threads(data["barrier"]),
                optional_threads(data["final"]),
                None,
                None,
                logtools.get("version"),
                logtools.get("log_sha256"),
                *matrix,
                "Archived Slurm and Gurobi records",
            ]
        )

    for p in ("300", "400", "500"):
        source = scale[p]
        key = [f"h{p}/sto/P0/K4", str(source["job"])]
        t = source["telemetry"]
        obs = next(r for r in t["matrix"]["observations"] if r["scope"] == "original")
        matrix = [int(obs[f]) for f in ("constraints", "variables", "nonzeros")]
        add_gurobi(
            key,
            t["threads"],
            t["slurm"],
            t["native_metadata"]["solver_peak_memory_decimal_gb"],
            matrix,
            t["logtools"],
        )
        add_archived_phases(key, t["resource_phases"])
        for r in t["thresholds"]:
            quality.append(
                [*key, r["gap"], r.get("native_seconds"), r.get("application_seconds"), r["status"]]
            )
    key = ["sto/P0/K2", str(rep["job"])]
    t = rep["resource_summary"]
    add_gurobi(
        key,
        t["gurobi_log_threads"],
        rep["slurm"],
        float(t["native_termination"]["solver_peak_memory_bytes"]) / 1e9,
        [772837, 14170754, 52408486],
        rep["logtools"],
    )
    add_archived_phases(key, t["phases"])
    for r in t["thresholds"]:
        quality.append(
            [*key, r["gap"], r.get("native_seconds"), r.get("application_seconds"), r["status"]]
        )

    for r in s6:
        key = [r["case"], r["job"]]
        runs.append(
            [
                *key,
                r["status"],
                r["node"],
                integers(r["job_cpus"]),
                integers(r["step_cpus"]),
                integers(r["affinity_cpus"]),
                r["requested_memory"],
                scalar(r["job_wall_s"]),
                scalar(r["step_MaxRSS_GiB"]),
                None,
                optional_threads(r["gurobi_thread_ceiling"]),
                optional_threads(r["gurobi_threads_barrier"]),
                optional_threads(r["gurobi_threads_final"]),
                scalar(r["optimization_cpu_eq"]),
                integers(r["optimization_active_threads_peak"]),
                r["grblogtools_version"],
                r["log_sha256"],
                None,
                None,
                None,
                "S6 instrumented runs",
            ]
        )
    for r in read_csv(args.s6 / "recursos-por-fase.csv"):
        phases.append(
            [
                r["case"],
                r["job"],
                r["phase"],
                scalar(r["wall_seconds"]),
                scalar(r["peak_sampled_tree_rss_gib"]),
                None,
                scalar(r["peak_sampled_root_threads_present"]),
                scalar(r["peak_threads_with_cpu"]),
                scalar(r["mean_cpu_equivalents"]),
                None,
                scalar(r["coverage_fraction"]),
                None,
                r["basis"],
            ]
        )
    for r in read_csv(args.s6 / "marcos-de-gap.csv"):
        quality.append(
            [
                r["case"],
                r["job"],
                float(r["threshold_pct"]) / 100,
                float(r["observed_s"]),
                None,
                r["basis"],
            ]
        )
    tab(
        "Computational Performance",
        "Job resources and Gurobi thread declarations",
        "Gurobi’s header, barrier and final thread counts describe distinct log "
        "observations. Slurm MaxRSS and Gurobi allocator peaks have different scopes "
        "and units.",
        "Case|Job|Status|Node|Job CPUs|Step CPUs|CPU affinity|Requested memory|Job "
        "elapsed (s)|Step MaxRSS (GiB)|Gurobi memory peak (GB)|Gurobi thread ceiling|"
        "Gurobi barrier threads|Gurobi final threads|Optimization CPU equivalents|Peak "
        "CPU-active threads|GRBLogTools version|Log SHA-256|Matrix rows|Matrix columns|"
        "Matrix nonzeros|Evidence",
        runs,
        f"{RESOURCE}, scale and replication logs, S6 GRBLogTools and telemetry",
    )
    tab(
        "Phase Telemetry",
        "Time, memory and thread activity by phase",
        "Log intervals, application spans and sampled resources keep their original "
        "scope. Some historical spans include build or extraction. Sampled memory peaks "
        "depend on coverage.",
        "Case|Job|Phase|Elapsed (s)|Sampled tree RSS (GiB)|Sampled cgroup memory (GiB)|"
        "Peak threads present|Peak CPU-active threads|CPU equivalents|Samples|Coverage "
        "fraction|Largest sample interval (s)|Evidence",
        phases,
        "Frozen phase records and S6 per-thread application telemetry",
    )
    tab(
        "Gap Milestones",
        "First observed relative gap thresholds",
        "Native and application time use different clocks. Rounded native log rows and "
        "instrumented callback observations retain their source resolution.",
        "Case|Job|Gap threshold fraction|Native first observation (s)|Application first "
        "observation (s)|Basis",
        quality,
        "Native progress logs, instrumented callbacks and S6 collection",
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=Path.cwd())
    for name in ("bundle", "audit", "scale", "catalog", "s6", "replication", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    tabs = make_tables(args)
    for name, obj in tabs.items():
        must(all(len(row) == len(obj["headings"]) for row in obj["rows"]), (name, "row width"))
    args.output.write_text(
        json.dumps(tabs, ensure_ascii=False, allow_nan=False) + "\n", encoding="utf-8"
    )
    print({name: len(tab["rows"]) for name, tab in tabs.items()})


if __name__ == "__main__":
    main()
