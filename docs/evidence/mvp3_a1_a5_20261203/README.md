# A1–A5: local reconstruction and numerical screening

The current 16-vector campaign is fully collected. The eight P5–P8 records
reuse accepted alpha vectors; they are not additional native observations.
See `synthesis_PTBR.md` for interpretation and `P5_P8_reuse_certificates.json`
for the product/scenario rows, original jobs, hashes and bound provenance.

The 160 horizon accounts, 9,600 monthly accounts and 3,440 warehouse decision
rows cover every original vector. The physical penalty CSV contains **unweighted**
scenario/month quantities; the coordinates and warehouse-use columns marked
expected use the original equiprobable scenarios. Static exposure is t-period;
flow, unmet demand, reception and shipping are t. Do not add these physical units.

Intervals are conservative frozen-validator **reconstruction consistency**
envelopes, not statistical intervals or bounds on optimal economic components.
The strict worst-versus-best rule leaves overlapping comparisons unresolved.
`robust_policy_menus.json` screens admissibility before dominance in a common
target K4 set, preserving each source K. P0/alpha/beta restrictions differ;
unqualified pooling would be misleading. DET and STO remain separate.

Local replay, from the repository root with the original package and TGZ files
in the paths declared in the streaming script:

```powershell
& 'C:\ProgramData\miniconda3\envs\venv313\python.exe' -X utf8 -I -B scripts/synthesize_mvp3_a1_a5.py --workers 2
& 'C:\ProgramData\miniconda3\envs\venv313\python.exe' -X utf8 -I -B scripts/report_mvp3_a1_a5.py
& 'C:\ProgramData\miniconda3\envs\venv313\python.exe' -X utf8 -I -B scripts/plot_mvp3_a1_a5.py
```

These commands perform local postprocessing only; they do not import an engine,
open a license or optimize. Cache reuse requires matching parser version, archive
hash and review hash. All nonzero records, including tiny negative residues, are
retained. Dense coverage is checked against each original accepted report.
The bound transfer retains native Z provenance; serialized objective rounding
differences are not overwritten.

Plotly (already installed in the local environment) produces two self-contained
HTML exhibits under `output/mvp3-a1-a5-20261203`: cost–service with capacity colour
and numerical envelopes, and parallel coordinates with separate DET/STO views.
The small figure specifications are versioned here; raw vectors, licensed data,
private caches and the bundled JavaScript HTML copies are not committed.

No additional experiment, geographic map, global Pareto certificate, VSS or EVPI
is implied. Verified geographic joins would be a separate descriptive extension.
