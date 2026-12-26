# Run the agricultural evidence workbench

Run the Dash server on your workstation, from the repository root in a
Python 3.13 environment with the existing geographic dependencies.

```sh
python -m pip install -e ".[geographic]"
python -m src.visualization.workbench
```

Open [the local workbench](http://127.0.0.1:8050) in a browser on the
same machine. Pass `--port 8051` if the default port is occupied. The
workbench binds to the loopback address and reads the tracked h215 evidence.
Keep the terminal running while using the panel. If the workstation restarts
or the server exits, start it again and reload the browser tab.
S9-A can run offline. English is the default. The header switches to
Portuguese (Brazil) or Spanish with the same scientific data and filters.
Switching languages opens the selected view at its default comparison.

## Workstation and NPAD responsibilities

The browser and Dash process run on the workstation. The remote integration
in S9-C/D will use the workstation's configured SSH connection to stage an
approved manifest on NPAD, submit a Slurm job, query accounting and transfer
the return. The NPAD login shell and compute nodes run command-line tools,
Singularity and the selected optimizer. They require no browser or
graphical session. Manual transfers and Slurm submissions remain available
until the SSH integration is qualified.

Select the deterministic or stochastic mode and a comparison. The controlled
views show the P0 investment sensitivity, β at K1 and α at K4. The nine
common menus per mode use the published target K4 admissibility checks and
keep each original job and investment multiplier. The data loader checks
interval classifications and the input hashes of the archived tables.
The comparison contains 16 distinct validated vectors and eight policy
reuse certificates. The failed STO/K2 attempt is excluded from those views.

Select a point or a plan in the focus field to inspect capacity installations,
economic components, penalties and service. The monthly plots display the
selected product and individual scenario across the 60 months. Switching
plans retains a product or scenario whenever it is present in the new plan.
The resources tab shows phase timings, job-level memory and thread
declarations, and the basis for each observed gap milestone.
The download contains the visible menu, source jobs, source K, physical
quantities, all interval endpoints, the certified dominators and the SHA-256
of each original archive.

The **Agricultural scale** link opens the separate S8 comparison within
the same page. It compares h500/STO/P0/K4, h600/STO/P0/K1 v4 and
h700/STO/P0/K1 using validated terminal evidence. It shows candidate installations by state
and separates opening indicators, installed capacity, investment,
operating cost and observed compute resources. h500/K4 and h700/K1 meet
all four tolerances in the nine scenarios. h600/K1 uses job 2346064 and
retains expected unmet demand of 2,470.71 t and emergency storage of
2.601 million tonne-periods. Its aggregate service is 99.999635%.
The scale CSV preserves all three source jobs, unrounded measures and
archive hashes. The configurations have different candidate sets,
selected routes and investment multipliers. Their comparison describes
observed outcomes with these joint changes.

The maps are optional. Supply an already qualified geographic SQLite snapshot
with `--geography-db PATH --snapshot KEY`. A plan map appears only for an
accepted, non-synthetic h215 record whose original archive SHA-256 matches the
comparison case. Geographic preparation is documented by
`python -m scripts.geographic_evidence prepare --help`. The workbench
continues to display numeric evidence when that geographic return is absent.

The scope of this implementation is S9-A in the [Sprint plan](mvp3_s9_dash_workbench.md).
Input editing, CONAB refresh, routing and remote orchestration belong to later
work packages.
