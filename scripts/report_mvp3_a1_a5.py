"""Publish local A1-A5 accounts, reuse proofs and conservative interval screening."""
# Long literal report paragraphs are kept as authored Markdown templates.
# ruff: noqa: E501

from __future__ import annotations

import csv
import hashlib
import math
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import synthesize_mvp3_a1_a5 as stream

OUT = stream.EVIDENCE / "mvp3_a1_a5_20261203"
PROFILES = {
    "P0": (None, None),
    "P1": (0.90, None),
    "P2": (0.95, None),
    "P3": (None, 0.60),
    "P4": (None, 0.50),
    "P5": (0.90, 0.60),
    "P6": (0.90, 0.50),
    "P7": (0.95, 0.60),
    "P8": (0.95, 0.50),
}


def table(name, rows):
    assert rows
    path = OUT / (name + ".csv")
    keys = list(dict.fromkeys(k for r in rows for k in r))
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=keys, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def robust_dominates(a, b):
    """Conservative independent-interval rule, including strictly better coordinate."""
    pairs = [
        (a["economic"][1], b["economic"][0]),
        (-a["service"][0], -b["service"][1]),
        (a["capacity"][1], b["capacity"][0]),
    ]
    return all(x <= y for x, y in pairs) and any(x < y for x, y in pairs)


def admissible(case, beta, alpha):
    """Horizon policy rows, product/scenario separately; positive shortage is conservative."""
    checks = []
    for h in case["horizon"]:
        if beta is not None:
            lhs, rhs = h["positive_unmet_t"], (1 - beta) * h["demand_t"]
            checks.append(
                {
                    "scenario": h["scenario"],
                    "product": h["product"],
                    "kind": "beta",
                    "lhs_t": lhs,
                    "rhs_t": rhs,
                    "tolerance_t": 1e-5 + 1e-8 * max(abs(lhs), abs(rhs)),
                    "accepted": lhs <= rhs + 1e-5 + 1e-8 * max(abs(lhs), abs(rhs)),
                }
            )
        if alpha is not None:
            lhs, rhs = h["export_t"], alpha * h["supply_t"]
            checks.append(
                {
                    "scenario": h["scenario"],
                    "product": h["product"],
                    "kind": "alpha",
                    "lhs_t": lhs,
                    "rhs_t": rhs,
                    "tolerance_t": 1e-5 + 1e-8 * max(abs(lhs), abs(rhs)),
                    "accepted": lhs <= rhs + 1e-5 + 1e-8 * max(abs(lhs), abs(rhs)),
                }
            )
    return all(c["accepted"] for c in checks), checks


def investment(case):
    ds = case["decisions"]
    return {
        "opened_candidates": sum(d["is_candidate"] and d["open"] > 0.5 for d in ds),
        "expanded_existing": sum(d["is_existing"] and d["expand"] > 0.5 for d in ds),
        "bulkified": sum(d["bulkify"] > 0.5 for d in ds),
        **{
            k + "_t": math.fsum(d[k] for d in ds)
            for k in (
                "candidate_capacity",
                "expansion_capacity",
                "bulk_capacity",
                "effective_static_capacity",
            )
        },
    }


def main():
    OUT.mkdir(exist_ok=True)
    items = list(stream.case_reports())
    cases, reviews, menu = {}, {}, {}
    for row, path, review, _ in items:
        c = stream.read(stream.CACHE / (row["case"].replace("/", "-") + ".json"))
        assert c["version"] == stream.VERSION
        assert c["review_sha256"] == hashlib.sha256(path.read_bytes()).hexdigest()
        assert review["validation"]["status"] == "accepted"
        cases[c["case"]], reviews[c["case"]], menu[c["case"]] = c, review, row
    assert len(cases) == 16
    horizon, monthly, penalties, warehouses, costs, coordinates = [], [], [], [], [], []
    diagnostics = []
    for key, c in cases.items():
        info = {"case": key, "mode": c["mode"], "profile": c["profile"], "K": c["K"]}
        horizon.extend({**info, **r} for r in c["horizon"])
        monthly.extend({**info, **r} for r in c["monthly"])
        penalties.extend({**info, **r} for r in c["expected_penalties_by_month"])
        n_scenarios = len({h["scenario"] for h in c["horizon"]})
        uses = defaultdict(lambda: defaultdict(list))
        for x in c["warehouse_use"]:
            uses[x["warehouse"]][x["quantity"]].append(x["value"] / n_scenarios)
        for d in c["decisions"]:
            warehouses.append(
                {
                    **info,
                    **d,
                    **{k + "_expected": math.fsum(v) for k, v in uses[d["warehouse"]].items()},
                }
            )
        reconstructed = reviews[key]["validation"]["reconstructed_costs"]
        for name, value in reconstructed.items():
            costs.append(
                {
                    **info,
                    "component": name,
                    "BRL": value,
                    "lower_BRL": c["component_intervals"][name][0],
                    "upper_BRL": c["component_intervals"][name][1],
                }
            )
        coord = {
            **info,
            **{
                k: menu[key][k]
                for k in ("economic_cost_BRL", "capacity_penalty_BRL", "gap_fraction")
            },
            "aggregate_service_ratio": c["service_ratio"],
            "minimum_product_scenario_service_ratio": min(h["service_ratio"] for h in c["horizon"]),
            "max_product_scenario_export_share": max(
                h["export_t"] / h["supply_t"] for h in c["horizon"]
            ),
            **investment(c),
        }
        for label, interval in c["intervals"].items():
            coord[label + "_lower"], coord[label + "_upper"] = interval
        stocks = defaultdict(list)
        for r in c["monthly"]:
            stocks[r["period"]].append(r["stock_t"] / n_scenarios)
        expected_stock = {t: math.fsum(v) for t, v in stocks.items()}
        peak = max(expected_stock, key=expected_stock.get)
        coord.update(
            {
                "peak_expected_stock_period": peak,
                "peak_expected_stock_t": expected_stock[peak],
                **{
                    "expected_" + field + "_t": math.fsum(h[field + "_t"] for h in c["horizon"])
                    / n_scenarios
                    for field in (
                        "supply",
                        "demand",
                        "served",
                        "export",
                        "final_stock",
                        "positive_unmet",
                        "DD",
                    )
                },
                **{
                    "expected_" + kind + "_quantity": math.fsum(
                        r["quantity"] for r in c["expected_penalties_by_month"] if r["kind"] == kind
                    )
                    / n_scenarios
                    for kind in ("static", "reception", "shipping")
                },
            }
        )
        for name, point in (
            ("economic", coord["economic_cost_BRL"]),
            ("capacity", coord["capacity_penalty_BRL"]),
            ("service", coord["aggregate_service_ratio"]),
        ):
            assert coord[name + "_lower"] <= point <= coord[name + "_upper"], key
        coordinates.append(coord)
        diagnostics.append(
            {
                **info,
                "max_abs_monthly_mass_residual_t": max(
                    abs(h["mass_residual_t"]) for h in c["monthly"]
                ),
                "max_abs_horizon_mass_residual_t": max(
                    abs(h["mass_residual_t"]) for h in c["horizon"]
                ),
                "max_abs_monthly_domestic_residual_t": max(
                    abs(h["domestic_residual_t"]) for h in c["monthly"]
                ),
                "negative_residues_retained": c["negative_residue_by_family"],
                "original_full_primal_validation": "accepted",
                "monthly_rows": len(c["monthly"]),
                "horizon_rows": len(c["horizon"]),
                "archive_sha256": c["archive_sha256"],
                "counts": c["counts"],
            }
        )
    table("A1_horizon_product_scenario", horizon)
    table("A2_monthly_product_scenario", monthly)
    table("A3_physical_penalties_scenario_month", penalties)
    table("A3_cost_components", costs)
    table("A4_warehouse_investment_use", warehouses)
    table("A5_coordinates_intervals", coordinates)

    certificates = []
    for mode in ("det", "sto"):
        for profile in ("P5", "P6", "P7", "P8"):
            source = f"{mode}/{'P3' if profile in ('P5', 'P7') else 'P4'}/K4"
            c, review = cases[source], reviews[source]
            beta, alpha = PROFILES[profile]
            accepted, checks = admissible(c, beta, alpha)
            assert accepted, (mode, profile)
            summary = review["summary"]
            cert = {
                "case": f"{mode}/{profile}/K4",
                "status": "accepted_reused_vector",
                "source_case": source,
                "source_archive_sha256": c["archive_sha256"],
                "source_review_sha256": c["review_sha256"],
                "source_job": review.get("scheduler", {}).get("job")
                or review.get("request", {}).get("allocation", {}).get("SLURM_JOB_ID"),
                "beta": beta,
                "alpha": alpha,
                "checks": checks,
                "minimum_product_scenario_service_ratio": min(
                    h["service_ratio"] for h in c["horizon"]
                ),
                "inherited_penalized_objective_bound_BRL": summary["objective_bound"],
                "original_incumbent_penalized_objective_BRL": summary["objective"],
                "bound_transfer": "Alpha-only feasible superset; unchanged objective; incumbent passes added beta rows. Original bound remains a valid lower bound for combined policy.",
                "new_native_status": None,
                "new_native_seconds": None,
                "new_optimizer_calls": 0,
                "original_native_status": summary["status"],
                "original_gap_fraction": summary["common_relative_gap"],
                "intervals": c["intervals"],
            }
            certificates.append(cert)
    stream.write(OUT / "P5_P8_reuse_certificates.json", certificates)

    comparisons, menus = [], []
    for mode in ("det", "sto"):
        for profile, (beta, alpha) in PROFILES.items():
            # Every source has K<=4. Increasing only candidate/expansion ceilings preserves
            # these plans. This is a target-K4 common feasible set, not a new K4 solve.
            available = [
                c for c in cases.values() if c["mode"] == mode and admissible(c, beta, alpha)[0]
            ]
            dominated = {}
            for b in available:
                ds = [
                    a["case"]
                    for a in available
                    if a["case"] != b["case"] and robust_dominates(a["intervals"], b["intervals"])
                ]
                dominated[b["case"]] = ds
                for a in available:
                    if a["case"] != b["case"]:
                        comparisons.append(
                            {
                                "mode": mode,
                                "target_profile": profile,
                                "target_K": 4,
                                "candidate_A": a["case"],
                                "candidate_B": b["case"],
                                "robust_A_dominates_B": a["case"] in ds,
                            }
                        )
            menus.append(
                {
                    "mode": mode,
                    "target_profile": profile,
                    "target_K": 4,
                    "admissible_observed_vectors": [c["case"] for c in available],
                    "robustly_dominated_by": dominated,
                    "not_certified_dominated": [k for k, v in dominated.items() if not v],
                }
            )
    table("robust_pairwise_policy_screen", comparisons)
    stream.write(OUT / "robust_policy_menus.json", menus)
    contrasts = []
    by = {r["case"]: r for r in coordinates}
    for mode in ("det", "sto"):
        for left, right, label in (
            ("P0/K1", "P0/K2", "P0 K1 to K2"),
            ("P0/K2", "P0/K3", "P0 K2 to K3"),
            ("P0/K3", "P0/K4", "P0 K3 to K4"),
            ("P0/K4", "P3/K4", "alpha60 versus P0 at K4"),
            ("P0/K4", "P4/K4", "alpha50 versus P0 at K4"),
            ("P1/K1", "P2/K1", "beta95 versus beta90 at K1"),
        ):
            a, b = by[f"{mode}/{left}"], by[f"{mode}/{right}"]
            contrasts.append(
                {
                    "mode": mode,
                    "contrast": label,
                    "from": a["case"],
                    "to": b["case"],
                    **{
                        "delta_" + k: b[k] - a[k]
                        for k in (
                            "economic_cost_BRL",
                            "aggregate_service_ratio",
                            "capacity_penalty_BRL",
                            "candidate_capacity_t",
                            "expansion_capacity_t",
                            "bulk_capacity_t",
                        )
                    },
                    "interpretation": "Observed incumbent contrast, not isolated-component optimum or factorial causal effect",
                }
            )
    table("A5_conditional_contrasts", contrasts)
    summary = {
        "schema": "mvp3-a1-a5-local-synthesis-v1",
        "date": "2026-12-03",
        "accepted_original_vectors": 16,
        "combined_reuse_certificates": 8,
        "new_solver_calls": 0,
        "new_npad_actions": 0,
        "remaining_terminal_collections_for_current_campaign": 0,
        "diagnostics": diagnostics,
        "coordinates": coordinates,
        "numerical_envelopes": {
            "absolute_tolerance": 1e-5,
            "relative_tolerance": 1e-8,
            "cost": "Hull of original/reconstructed component values expanded by frozen validator absolute, relative and sparse rounding budgets; outward binary64 rounding; summed components.",
            "service": "Exact binary64 superaccumulator delivered/demand; hull with demand-minus-unmet ratio, expanded by summed local domestic-balance tolerances divided by horizon demand. Equal STO weights cancel exactly.",
            "scope": "Conservative reconstruction consistency envelopes for exported incumbents. Not confidence intervals, true-optimum coordinate bounds or native Z-gap intervals. Overlap is unresolved; no epsilon preference.",
        },
        "A1": "Input supply+initial stock reconciled against domestic deliveries+exports+final stock for every product/scenario; DD cancels, not double-counted.",
        "A2": "All 60 chronological monthly accounts exported. Same-month delivery/shortage balance and original accepted local physical validation retained; no backlog variable or future supply borrowing.",
        "A3": "Static exposure t-period, reception/shipping/unmet t kept separate. Scenario/month physical quantities are unweighted; expected costs and warehouse use use original equal probabilities.",
        "A4": "All 215 warehouse decisions per original vector plus expected use exported, including unchanged/closed warehouses. No geography inferred from warehouse identifiers.",
        "A5": "12 conditional observed contrasts; 18 target-mode/policy menus at K4 with feasibility screening. Source K preserved; increased K ceilings do not constitute new solves.",
        "limits": [
            "Observed finite cohort, not global Pareto frontier",
            "DET/STO separate",
            "No geographic map claimed",
            "Economic components not separately optimal",
            "No VSS/EVPI",
            "P5-P8 do not add independent observations",
        ],
    }
    stream.write(OUT / "summary.json", summary)
    make_note(summary, menus, certificates)
    print(
        {
            "unique_vectors": 16,
            "reuse_certificates": len(certificates),
            "monthly_rows": len(monthly),
            "horizon_rows": len(horizon),
            "warehouse_rows": len(warehouses),
            "robust_dominance_pairs_by_target": sum(x["robust_A_dominates_B"] for x in comparisons),
        }
    )


def make_note(summary, menus, certificates):
    lines = [
        "# Síntese A1–A5 e dominância numérica — 03/12/2026",
        "",
        "A janela atual está coletada: **16 vetores originais aceitos, oito certificados P5–P8 por reutilização e nenhuma coleta terminal pendente**. Nenhum novo solver, job ou merge foi executado.",
        "",
        "## A1–A5",
        "",
    ]
    for key in ("A1", "A2", "A3", "A4", "A5"):
        lines.append(f"- **{key}:** {summary[key]}")
    lines += [
        "",
        "## Coordenadas observadas",
        "",
        "Custos em bilhões de BRL; serviço em %. Custo econômico exclui as quatro penalidades. Capacidade soma somente os três custos de excesso.",
        "",
        "| Vetor | Econômico | Serviço agregado | Mínimo produto/cenário | Penalidade capacidade |",
        "|---|---:|---:|---:|---:|",
    ]
    for r in summary["coordinates"]:
        lines.append(
            f"| {r['case']} | {r['economic_cost_BRL'] / 1e9:.6f} | {r['aggregate_service_ratio'] * 100:.8f} | {r['minimum_product_scenario_service_ratio'] * 100:.8f} | {r['capacity_penalty_BRL'] / 1e9:.6f} |"
        )
    lines += [
        "",
        "## Destinação, estoque e investimento (A1–A4)",
        "",
        "Toneladas em milhões; STO usa expectativas. Transferências DD são manuseamento interno, não destinação adicional.",
        "",
        "| Vetor | Exportação Mt | Estoque final Mt | Pico estoque Mt (mês) | Candidatos abertos | Existentes expandidos |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for r in summary["coordinates"]:
        lines.append(
            f"| {r['case']} | {r['expected_export_t'] / 1e6:.6f} | {r['expected_final_stock_t'] / 1e6:.6f} | {r['peak_expected_stock_t'] / 1e6:.6f} ({r['peak_expected_stock_period']}) | {r['opened_candidates']} | {r['expanded_existing']} |"
        )
    lines += [
        "",
        "Restringir a exportação não cria demanda doméstica adicional: nos vetores observados, a retenção aparece sobretudo nos estoques, inclusive ao final do horizonte com estoque terminal livre. A exposição estática acumulada é outra medida, em t-período. Todos os 69 candidatos são abertos; as capacidades e a expansão dos existentes variam entre os planos. Isso não prova que cada componente econômico ou investimento seja ótimo isoladamente.",
        "",
    ]
    lines += [
        "",
        "## P5–P8",
        "",
        "A linha de serviço é verificada separadamente por produto/cenário. P5/P7 herdam P3; P6/P8 herdam P4, em cada modo e K4. Cotas inferiores de Z são transferidas do problema alfa, um superconjunto com objetivo idêntico. Estado/tempo nativos não são fabricados para a reutilização.",
        "",
    ]
    for c in certificates:
        lines.append(
            f"- {c['case']} ← {c['source_case']}: aceito; serviço mínimo {100 * c['minimum_product_scenario_service_ratio']:.10f}%."
        )
    lines += [
        "",
        "## Intervalos e dominância robusta",
        "",
        summary["numerical_envelopes"]["cost"],
        "",
        summary["numerical_envelopes"]["service"],
        "",
        "Não são intervalos estatísticos nem cotas do ótimo econômico. Aplicou-se estritamente pior(A) ≤ melhor(B) nos custos e pior(A) ≥ melhor(B) no serviço, com uma desigualdade estrita. Sobreposição permanece não resolvida; não se usa percentual de indiferença. Os valores exatos dos intervalos estão no CSV A5.",
        "",
        "Cada menu usa um conjunto-alvo comum em K4, mantendo o K original de cada testemunha. Só entram vetores admissíveis na política-alvo. Os modos permanecem separados. Reutilização em K4 não significa nova otimização nesse K.",
        "",
        "| Modo/política-alvo K4 | Admissíveis | Dominados certificados | Não certificados dominados |",
        "|---|---:|---:|---|",
    ]
    for m in menus:
        dom = sum(bool(v) for v in m["robustly_dominated_by"].values())
        lines.append(
            f"| {m['mode']}/{m['target_profile']} | {len(m['admissible_observed_vectors'])} | {dom} | {', '.join(m['not_certified_dominated'])} |"
        )
    max_mass = max(d["max_abs_horizon_mass_residual_t"] for d in summary["diagnostics"])
    max_dom = max(d["max_abs_monthly_domestic_residual_t"] for d in summary["diagnostics"])
    lines += [
        "",
        "## Limites e continuidade",
        "",
        f"Resíduo máximo absoluto no balanço de horizonte por produto/cenário: {max_mass:.12g} t. Resíduo mensal doméstico agregado máximo: {max_dom:.12g} t. Não se substituem esses resíduos por zeros; a aceitação física usa as linhas e tolerâncias da validação original.",
        "",
        "A4 entrega todas as decisões por warehouse e seus usos esperados; não foi produzido mapa geográfico nem inventada localização a partir dos códigos. Comparações de investimento são descritivas de planos completos admissíveis.",
        "",
        "A campanha atual pode ser encerrada para esta síntese. Novas sementes, penalidades, populações ou execuções sem emergências seriam extensões científicas distintas, não coletas faltantes. A fronteira é observada; casos sem dominador certificado incluem comparações não resolvidas e não constituem prova de eficiência global.",
        "",
        "S2-C: PR168 já integrada. S2-D: contas e certificados presentes nesta pasta. S3-E: integrar números e figuras à PR169 Draft, preservando o prefixo PR157; revisão dos autores precede qualquer merge editorial.",
        "",
    ]
    (OUT / "synthesis_PTBR.md").write_text("\n".join(lines), encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
