# S8-C capacity-ranked warehouse expansion and routing qualification

The [archive recovery and incremental routing protocol](mvp3_s8_archived_osrm_recovery.md) updates the distance coverage reported below. The historical full h500 matrix provides 286,500 archival W pairs. The h500 route-selection replay reproduced all 115,400 frozen product arcs. Use the v2 SQLite database and v5 workbook for the current coverage.

The author directed the expansion to maximize the registered static capacity of the new candidates. The 500 frozen warehouses are the common anchor. Keep their original membership and order. Eligible additions are CDA records marked `Candidato` outside h500 with finite positive registered static capacity and valid latitude and longitude. Sort by static capacity descending and break ties by CDA ascending. Select the first 100, 200, 300 and 400 entries for h600, h700, h800 and h900. This maximizes the sum of registered capacity among new candidates for each fixed population under the stated eligibility conditions. The size labels count all warehouses, including the 146 existing sites. Research capacity ceilings and capital costs for new candidates require a separately verified input mapping before optimization.

The documented reconstruction of the prior selection used strata of UF, warehouse type and static capacity quartile, with a deterministic hash ordering. It reproduced the h300 and h400 memberships. Its recalculated h500 differs from the frozen list by one candidate per direction, Uberlândia and Tupã. The validated h500 data determine the anchor. The earlier stratified projection remains in the S8 record as sensitivity evidence. The new capacity-ranked design defines the extension. Its comparison with historical h sizes captures both the addition of sites and a deliberate change in the selection criterion.

| STO/P0 extension | New candidates beyond h500 | Cumulative additional registered capacity (t) | Smallest new candidate (t) | Directed OD/DC/DD requirements | Historically available pairs |
|---|---:|---:|---:|---:|---:|
| h600/K1 | 100 | 13,902,204 | 102,580 | 403,800 | 60,222 |
| h700/K1 | 200 | 23,385,409 | 88,000 | 541,100 | 60,222 |
| h800/K1 | 300 | 31,288,624 | 71,730 | 698,400 | 60,222 |
| h900/K1 | 400 | 38,040,204 | 64,160 | 875,700 | 60,222 |

The 400 CDA records have 383 distinct latitude/longitude pairs. Retain the legal identifiers provisionally and flag coincident locations in the workbook for comparison with the source registry. A shared map coordinate is insufficient to establish that two CDA records identify the same physical asset. Confirm location, operational status and nonduplicated capacity before using the selection to inform actual infrastructure investments.

## Local artifacts and identities

- `agrologistic_warehouse_registry_v4.xlsx` contains the prior registry and four S8 sheets with membership order, counts, repeated coordinates, study controls and road coverage. The previous workbook remains the version used by historical cases.
- `agrologistic_s8_cases_v1.sqlite3` holds population memberships, the STO/P0 K1 case sequence and K4 references, 262,072 frozen product-specific selected arcs, 60,222 unique directed measurements from normalized v2 and 875,700 directed pair requirements for the extension. The measures remain in the historical OSRM layer. Where a pair has no saved measure, a left join reports it as pending.
- `s8c-receipt.json` records the aggregate checks and SHA-256 of the source registry and normalized manifest. XLSX and SQLite stay in the local research archive. Git stores aggregate evidence, methods and preparation code.

## Road-materialization protocol

1. Fix the OSRM engine version, driving profile and immutable Brazilian road-graph identity, including source PBF, preprocessing settings, profile and graph files. Record the graph by SHA-256 and the exact identifier used by the local OSRM pair cache. Recover the preserved NPAD road cache if available. Reuse historical measures in a new complete matrix only after matching route provenance and coordinate identity.
2. Prepare the complete W matrix in descending nested coverage. With 37 origins and 37 consumers, OD is `37 × h`, DC is `h × 37` and DD is `h × (h - 1)`. This excludes self-pairs and direct origin-to-customer flow. Distance records are directional, independent of product. Subsequent graph selection expands admissible product arcs.
3. Acquire OSRM Table measurements on an authorized instance of the pinned graph. The script writes one CSV per family and uses the persistent OSRM pair cache. Each cell records metres, seconds and route source. Transport failures, unlabeled fallbacks and out-of-scope pairs stop that batch. Same-coordinate CDA pairs can legitimately have zero road distance and retain their identities. Record unresolved snapping or road connectivity explicitly.
4. Import each verified CSV into a new OSRM measurement layer. A directed pair with a different value in the same layer stops import. Keep completeness by family and population in that single layer. Apply the frozen 20% route selection and connectivity repairs only once full inputs exist. Compare weights and lost or added arcs, including routes used by the h500 bottleneck, then run the reachability and chronology checks. For a controlled comparison of added sites, keep a separate graph specification that retains the prior qualified arcs and documents the resulting graph size.
5. Qualify costs and physical parameters, recalculate optimistic reception cuts and record model dimensions and memory estimates. A material change of road-graph data requires a contemporaneous h500 comparison. The names h600 through h900 describe cadastral populations until those checks pass.

```powershell
python -B scripts/mvp3_s8/warehouse_cases.py build <registry-v3.xlsx> <frozen-inputs-v2.zip> <cases.sqlite3> <receipt.json>
python -B -m scripts.mvp3_s8.route_s8_osrm <cases.sqlite3> <routes-OD.csv> --h 600 --family OD --base-url <approved-OSRM-service> --dataset-id <immutable-dataset-id> --cache <cache.sqlite3>
python -B scripts/mvp3_s8/warehouse_cases.py import-osrm <cases.sqlite3> <routes-OD.csv> --layer <new-layer> --graph-sha256 <graph-sha256> --engine-version <version>
```

Repeat routing and import for DC and DD. Reuse the same graph identity, layer and persistent cache when extending the h600 pilot. The local archive review recovered the historical selected routes. It found no local working OSRM instance with the approved graph and no complete new-population matrices. For h900, 815,478 pairs have no historical measurement and 60,222 pairs have historical measurements available for provenance reconciliation.

## h500/STO/P0/K1 pilot

The pilot uses the original h500 route graph, Jan 2021 to Dec 2025, nine equally weighted scenarios and neutral P0. The wrapper is derived from the accepted scale package without changing its optimization source. The preflight confirms effective input SHA-256 `71d018b4a3d81f9212e5d2cde55e1315ad83d8a71ce22b9ea3919ddc38310bc5` and an estimate of 63,696,344 variables. It was performed under a native import block. The package contains a one-case Slurm worker on amd-3tb with 32 CPUs, 960 GiB, eight native solver hours and twelve Slurm hours, consistent with the accepted K4 comparison. Its manual launch uses a new results directory and the standard NPAD evidence collection. The pilot measures the four penalties and economic costs under K1. The arithmetic result already excludes zero emergency reception under the frozen graph.
