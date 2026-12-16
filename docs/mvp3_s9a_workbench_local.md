# Run the h215 evidence workbench

From the repository root, use a Python 3.13 environment with the existing
geographic dependencies.

```sh
python -m pip install -e ".[geographic]"
python -m src.visualization.workbench
```

Open [the local workbench](http://127.0.0.1:8050). Pass `--port 8051` if the
default port is occupied. The workbench binds to the loopback address. It
reads the tracked h215 evidence without initializing a solver, setting up a
road service, or submitting an experiment.

Select the deterministic or stochastic mode and a comparison. The controlled
views show the P0 investment sensitivity, β at K1 and α at K4. The nine
common menus per mode use the published target K4 admissibility checks and
keep each original job and investment multiplier. The data loader checks
interval classifications and the input hashes of the archived tables.
The comparison contains 16 distinct validated vectors and eight policy
reuse certificates. The failed STO/K2 attempt is excluded from those views.

Select a point or a plan in the focus field to inspect capacity installations,
economic components, penalties and service. The monthly plots display the
selected product and individual scenario across the 60 months. The resources
tab shows the available per-job telemetry and preserves missing observations.
The download contains the visible menu, source jobs, source K, physical
quantities, all interval endpoints and the certified dominators.

The maps are optional. Supply an already qualified geographic SQLite snapshot
with `--geography-db PATH --snapshot KEY`. A plan map appears only for an
accepted, non-synthetic h215 record whose original archive SHA-256 matches the
comparison case. Geographic preparation is documented by
`python -m scripts.geographic_evidence prepare --help`. The workbench
continues to display numeric evidence when that geographic return is absent.

The scope of this implementation is S9-A in the [Sprint plan](mvp3_s9_dash_workbench.md).
Input editing, CONAB refresh, routing and remote orchestration belong to later
work packages.
