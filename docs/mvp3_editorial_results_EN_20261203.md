# MVP3.0 methodological and results update — editorial draft

Author scope clarification,3December2026: this is a working note, not a new
article title or abstract. The article derivative is now in
`manuscript/mvp3-review/`; it restores the approved PR157 prefix byte-for-byte.
Only Materials and methods and subsequent sections are edited. PR168 has
merged; this PR169 editorial revision remains Draft against develop.

**Cut-off: 3 December 2026. Meeting: 14 December 2026.**
This update supplements the historical Rev4 methodological plan. It remains
open for coauthor review and the continuing vector-based synthesis. It is not
a new optimization campaign or a revision of the preserved MVP2 manuscript.

## Revised experimental questions

The native DET and two-stage STO implementations share the W network,
investment decisions, chronological monthly data, and four explicit penalty
components: unmet domestic demand, static storage excess, reception excess,
and shipping excess. STO uses nine equally weighted scenarios, common
investment decisions, and scenario-dependent operations. Investment is charged
once; probabilities weight operating costs and penalties, not physical feasibility.

The v2 derivation orders January 2021–December 2025 chronologically and
recomputes cumulative bounds. Original workbooks, v1 results, failed attempts,
and original vectors remain preserved. Only accepted chronological v2 cases
support the results below.

Two questions must be kept separate. First, P0 searches K=1,2,3,4,5,6 in order
for the first validated reference with all four components zero within frozen
tolerances in every scenario. Both modes stopped at **Kref=4**. Second, the
β experiment asks for the smallest integer K meeting a domestic service floor
when capacity emergencies remain allowed and penalized. All four β90/95
experiments already meet their floors at **K=1**, the smallest tested admissible
integer. No K2/K3 is needed to establish these service minima.

## Accepted β results at K=1, α inactive

| Mode | β | Minimum product/scenario service | Aggregate service | Economic cost, billion BRL | Native gap of penalized objective |
|---|---:|---:|---:|---:|---:|
| DET | 90% | 90% | 95.901504% | 390.483608 | 0.0000834201% |
| STO | 90% | 90% | 95.901504% | 392.205292 | 0.0014171683% |
| DET | 95% | 95% under tolerance | 97.950752% | 395.399734 | 0.0018830868% |
| STO | 95% | 95% | 97.950752% | 397.506696 | 0.0013425900% |

All four native returns are optimal under the solver tolerances and have
accepted independent validation, with zero failures and complete vectors.
Maize service is 100%; soybean service binds at the requested floor.
Aggregate STO service is expected delivery divided by expected demand and
must not replace the minimum over product/scenario rows.

| Case | Unmet demand, Mt | Static excess, million t-period | Reception excess, Mt | Shipping excess, Mt |
|---|---:|---:|---:|---:|
| DET90 | 27.776020 | 101.215053 | 57.340372 | 25.509260 |
| STO90 | 27.776020 | 101.563367 | 67.429493 | 30.633291 |
| DET95 | 13.888010 | 147.369326 | 57.340372 | 25.165107 |
| STO95 | 13.888010 | 147.530196 | 67.429948 | 30.275674 |

STO quantities are expectations. Static excess is accumulated exposure, not
distinct grain volume or installed capacity. These K1 witnesses do not show
that ordinary capacity suffices without emergencies. Penalized excess also
does not certify that emergency equipment exists or that the plan is operationally
implementable. The purpose is an academic model, with no deployment intended.

Raising β from 90% to 95% increases the economic component of the accepted
incumbents by BRL 4.916126 billion in DET (1.258984%) and BRL 5.301404 billion
in STO (1.351691%). These are descriptive component differences; the optimized
objective additionally includes penalties. The native bound intervals establish
a positive increase in the penalized optimum: BRL 816.224866–816.459963 billion
in DET and BRL 807.645267–807.983840 billion in STO. An objective gap does not
certify separate optimality of the economic component.

## Export ceilings at fixed Kref=4

DET α60 and α50 retain 100% domestic service. Their economic costs are
BRL 402.332055 and 423.354976 billion, and static excess is 49.752374 and
773.267878 million t-period, respectively. Both soybean export shares bind.
STO α60 retains 100% domestic service in all nine scenarios, with economic
cost BRL 404.892323 billion and expected static excess 175.458544 million
t-period. Its positive reception and shipping excesses, 13.3333 t and
282.9013 t, must not be rounded to zero.

STO α50/2309702 is now accepted after intact retransmission (SHA e09d925f...). Economic cost is BRL429.156412billion, aggregate service99.976428%, and native gap0.005138%. Expected shortage159,749.0305t is positive in four scenarios; static excess799.496175million t-period, reception13.3333t and shipping2,701.7228t remain positive. The original failure was a transfer problem, not a reason to repeat the solve.

The scenario shortage total bounds each product shortage from above. Each such bound is below5% of its product/scenario demand, proving beta90/95 and allowing P6/P8 reuse without a new native solve. Minimum product/scenario service is conservatively bounded below by99.724983%; this is not its exact disaggregated service.

At K4, accepted P0 vectors satisfy β90/95 and can be reused with their original
lower bounds. Accepted α vectors with zero domestic shortage also satisfy
the combined β controls. Record vector reuse and transferred bounds explicitly;
do not fabricate a new native status, gap, runtime, or solve count. DET P5/P7
reuse P3, DET P6/P8 reuse P4, and STO P5/P7 reuse P3. STO P6/P8 reuse P4 with the sufficient bound above.

## Interpretation and remaining editorial work

Explain the relation between investment opportunities, stocks, domestic
deliveries, exports, and emergency capacity using existing vectors and A1–A5.
Do not interpret a simple DET/STO cost difference as VSS or EVPI. Do not infer
infeasibility from timeout, missing incumbents, memory failure, or a truncated
transfer. A separate experiment without emergency capacity would ask a new
question and has not been run.

The 43-slide Spanish presentation has been updated in its existing editable
session. Keep that deck and this English text aligned through the 11–13 December
cut-off. Complete vector-based investment/disposition summaries,
and review claims with coauthors before closing this editorial PR. Larger
populations and additional contrasts require a scientific decision after the
meeting; no automatic continuation is planned.

## Evidence

- `docs/evidence/mvp3_beta_K1_all_four_summary_20261203.json`
- `docs/checkpoints/20261203_beta_K1_all_four_accepted_closed.md`
- `docs/evidence/mvp3_reference_status_20261201.json`
- `docs/evidence/mvp3_reference_alpha_beta_accounting_20261202.json`
- Original per-case reviews in `docs/evidence/`, with archive hashes and bounds
- `docs/mvp3_continuity_sprints_prs_20261203.md`
