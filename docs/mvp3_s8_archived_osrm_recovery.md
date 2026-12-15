# Incremental OSRM qualification for S8

The archived full h500 workbook contains 286,500 directed W road distances and 1,369 OC distances. The recovered SQLite version stores the W distances with duration and provenance. The 60,222 selected directed pairs in the frozen source agree exactly. The comparison used the origin, warehouse and customer coordinates in their own roles. The four S8 populations keep the published h500 membership and apply the previously selected capacity ranking to new candidates.

| Population | Full W matrix | Recovered from h500 | Additional measurements |
|---|---:|---:|---:|
| h600 | 403,800 | 286,500 | 117,300 |
| h700 | 541,100 | 286,500 | 254,600 |
| h800 | 698,400 | 286,500 | 411,900 |
| h900 | 875,700 | 286,500 | 589,200 |

The frozen experiment uses its original selected arcs. Replaying the 20% rule and the existing coverage repair from the recovered matrix reproduced all 115,400 product arcs exactly, with 7,400 OD, 8,000 DC and 100,000 DD. The replay preserved their direction and product labels. The recovered distances fill the historical block for preparing the S8 networks.

New measurements need the same OSRM v6.0.0 driving profile, MLD preprocessing and Brazilian extract dated 2026-09-01. The release receipt pins the PBF, container and profile. Keep the SHA-256 of the graph manifest associated with the active endpoint. The previous coverage estimate counted the selected arcs. This recovery used archived measurements.

## Read-only NPAD inventory

Run the following in the NPAD shell to locate the preserved routing assets. Check the data and image identity against the release receipt before any approved acquisition.

```bash
osrm_root="$HOME/osrm-agrologistic"
find "$osrm_root/data/brazil-260901" -maxdepth 2 -type f \
  \( -name '*.osm.pbf' -o -name '*.osrm*' \) -printf '%s %p\n'
stat -- "$osrm_root/images/osrm-backend-v6.0.0-amd64.sif" \
  "$osrm_root/cache/policy-pairs-v020.sqlite3"
```

If the preprocessed graph is absent, use the preprocessing commands and resource pattern in `scripts/materialize_policy_osrm_population.slurm` from an approved allocation. Preserve the original cache and inputs. The previous NPAD recipe records the input PBF, Singularity image and driving-profile checksums and sets the returned data version to `brazil-260901-osrm-v6.0.0-driving-mld`. The routing endpoint must be accessible to the client process. Use a per-attempt working directory for the database copy, CSVs and new cache.

## Acquire and assemble h600

Set `AGRO_OSRM_URL`, `AGRO_OSRM_DATASET_ID` and `AGRO_OSRM_GRAPH_SHA256` to the endpoint, full composite identity from the receipt and the verified active graph manifest hash. Transfer the recovered local SQLite file to a new S8 directory. Start acquisition first at h600. The module must be run from the repository root with the project's Python dependencies.

```bash
(
set -euo pipefail
s8_dir="$HOME/model-agrologistic-mvp30/s8c-h600"
agro_python="$HOME/venv313_g14/bin/python"
db="$s8_dir/agrologistic_s8_cases_v2.sqlite3"
for family in OD DC DD; do
  csv="$s8_dir/h600-$family-additions.csv"
  "$agro_python" -B -m scripts.mvp3_s8.route_s8_osrm "$db" "$csv" \
    --h 600 --family "$family" --base-url "$AGRO_OSRM_URL" \
    --dataset-id "$AGRO_OSRM_DATASET_ID" --cache "$s8_dir/road-cache.sqlite3" --incremental-h500
  "$agro_python" -B scripts/mvp3_s8/warehouse_cases.py import-osrm "$db" "$csv" \
    --layer s8c-v020-incremental --dataset-id "$AGRO_OSRM_DATASET_ID" \
    --graph-sha256 "$AGRO_OSRM_GRAPH_SHA256" --engine-version 6.0.0
done
"$agro_python" -B scripts/mvp3_s8/warehouse_cases.py export-incremental "$db" \
  "$s8_dir/h600-full-w.csv" --h 600 --layer s8c-v020-incremental
)
```

The incremental client first compares three fresh samples per family against the archived graph, checking data version, distance and duration. The remaining calls use the new local cache. A conflict or a missing pair prevents a complete export. The export retains the source layer by row. If a batch fails, preserve its partial file and use a new output path on retry with the same cache. This reuses completed OSRM cells.

Compare the new selected OD/DC/DD arcs with the frozen h500 sets after full h600 coverage. Then audit reachability, throughput bounds and the model input identities. For larger populations, new CSVs can be acquired with the same cache and imported into the same layer when the graph identity matches and previously measured pairs retain their exact values. The h500 K1 pilot is a separate solve using the original frozen matrix. It can proceed independently of this routing work under its execution instructions.
