# S8 agricultural comparison

The independently validated h500/STO/P0/K4 and h700/STO/P0/K1 plans
both serve all domestic demand and keep the four shortage and emergency
quantities within tolerance in each of the nine scenarios. The comparison
uses the observed plans over the common 60-month window.

| Measure | h500/K4 | h700/K1 |
|---|---:|---:|
| Candidates with an opening indicator | 354 | 554 |
| Candidates with positive installed capacity | 251 | 477 |
| Total installed candidate capacity, Mt | 28.139 | 29.548 |
| Mean capacity per installed candidate, thousand t | 112.1 | 61.9 |
| Investment, BRL billion | 36.937 | 37.429 |
| Operating cost, BRL billion | 336.957 | 337.217 |
| Economic cost, BRL billion | 373.895 | 374.646 |
| Common relative objective gap | 0.001710% | 0.094382% |

The larger registry supports 226 more physical installations and 1.41 Mt
more installed capacity in candidates. The economic cost difference is BRL
0.752 billion, about 0.20%, of which BRL 0.492 billion is investment and
BRL 0.260 billion is operation. Mato Grosso has the largest capacity gain
(4.14 to 8.36 Mt), and Paraná increases from 2.77 to 3.86 Mt. Mato Grosso do
Sul moves from 4.66 to 2.55 Mt. São Paulo illustrates how site counts and
capacity can diverge, growing from 33 to 62 installations while falling from
5.32 to 4.26 Mt.

The experimental contrast is a broader, lower-capacity-per-site portfolio
at the baseline multiplier versus a smaller registry with higher
investment ceilings. Both are useful screening configurations under
the stated data. K acts on the opening and expansion investment ceilings.
The comparison combines the effect of K, candidate eligibility and
selected road arcs. State totals can guide a closer look at accessibility,
seasonal pressure, and the static, receiving and shipping coefficients.
Municipal siting and investment recommendations would require local
validation of the cadastral records, distances and costs.

## Evidence and reconciliation

The [CEA scale comparison](../manuscript/cea-review) adds the independently
validated h600/STO/P0/K1 v4 incumbent between h500 and h700. With 454
installed candidates, h600 reached 99.999635% aggregate service at a
0.09079% relative gap. Its expected shortage was 2,470.71 t and its
emergency storage use was 2.601 million tonne-periods. The original
ceilings still yielded positive residuals in that observed plan.
h700 remains the first examined K1 case within all four tolerances.
The [h600 receipt](../manuscript/cea-review/h600-v4-evidence.json) records
the archive identity, validation and phase telemetry.

The [paired evidence](evidence/mvp3_s8_agricultural/scale-comparison.json)
contains the two archive hashes, effective input identities, unrounded
aggregates and telemetry. For each sealed archive, the warehouse decision
rows marked as candidates were joined by warehouse ID to the fixed registry
in SQLite v7. Opening flags were counted separately. Installed facilities
have candidate capacity above (10^{-7}) tonnes, with identical totals
under the retained validation cutoff. State totals reconcile to the full
accepted vectors. Economic cost is investment plus operation and excludes
the model's shortage and emergency penalties.

The preserved Gurobi logs and telemetry distinguish phase timings, Slurm
elapsed time and step RSS. Differences in node assignment and native thread
counts limit causal comparisons of runtime. Article Results and Appendix G
carry this paired comparison. The S9-A view reads the identical aggregate
JSON and keeps the h215 policy menus separate.
