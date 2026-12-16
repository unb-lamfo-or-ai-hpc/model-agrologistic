# Historical STO/W results at unscaled investment limits

The three MVP2 results are useful historical counterparts of P0/K1. They ran with neutral service and export policy and their first-stage installed and expansion capacities respect the current case-specific K1 ceilings. They used the same ordered warehouse memberships and every positive OD, DC and DD product arc in the archived vectors is present in the corresponding frozen MVP3 graph. The archive SHA-256 and the original validation and vector digests were checked before replay. The table uses one solver thread for each population. The h300 archive contains five thread arms with identical decision export hashes.

| Network | Original job | Domestic service | Economic cost (BRL billion) | Penalized objective (BRL billion) | Bound (BRL billion) | Gap |
|---|---:|---:|---:|---:|---:|---:|
| h300 | 2218193 | 91.3256% | 385.502 | 9,289.109 | 9,288.726 | 0.004119% |
| h400 | 2219884 | 91.3304% | 381.573 | 7,593.395 | 7,529.855 | 0.836784% |
| h500 | 2220382 | 91.6360% | 373.173 | 6,297.240 | 6,284.178 | 0.207432% |

The national service estimates and modeled costs describe the historical formulation. Its three priced shortfall terms cover unmet domestic demand, static capacity and reception. Shipping is a hard constraint in MVP2. The absence of a recorded shipping slack leaves that field blank in the historical CSV. MVP3 instead prices positive shipping slack at BRL 45,000 per tonne. The historical objective values and bounds remain specific to the older problem.

## Chronological reuse test

The monthly inventory recurrence uses the period ordering in the model. The MVP3 chronology correction changes the predecessor of nine of the 60 months in each tested input. The audit independently reconstructed incoming and outgoing warehouse flows from the original export and replayed the recurrence on each calendar. It kept the original absolute tolerance of 1e-5 and relative tolerance of 1e-8. Sparse missing entries represent zero. It also reconstructed an inventory series from the flows in chronological order as a feasibility check.

| Network | Checks in each order | Failures in original order | Failures in chronological order | Minimum chronological inventory if flows are kept (t) |
|---|---:|---:|---:|---:|
| h300 | 324,000 | 0 | 11,065 | -307,079 |
| h400 | 432,000 | 0 | 13,978 | -307,079 |
| h500 | 540,000 | 0 | 16,035 | -307,079 |

The chronological minimum demonstrates that recomputing inventories while keeping the original flows cannot yield a feasible vector. The old objectives, gaps and bounds cannot certify the present model. The archived investments can inform a prospective warm start because they pass the two capacity-ceiling checks. Full validation and solver acceptance would still be required for a new case. The audit ran offline and called no optimizer.

## Use in MVP3.0

Use the separate historical benchmark CSV and keep the three MVP3 chronological K1 result rows pending. The original runs are sufficient for a qualified comparison within MVP2. A chronological optimization is necessary for a new certified objective, service result and four-slack breakdown in MVP3. If that matched contrast remains useful, start with h500/P0/K1 and use its outcome to decide whether the h300 and h400 value is worth the extra computation. The historical archive is outside the MVP3-only Zenodo candidate.

The audit script takes the local folder of three scalar evidence archives, the frozen normalized-input ZIP, the directory with the three original redacted review JSONs and a new receipt path. It reads the t1 records as data and preserves the archived values. Archive paths, warehouse decisions and original private flows remain local.
