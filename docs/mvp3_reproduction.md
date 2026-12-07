# Reproducing MVP3.0

The [published edition](https://unb-lamfo-or-ai-hpc.github.io/model-agrologistic/) and [evidence guide](mvp3_evidence.md) are available before any setup. Choose the level of reproduction that matches your question.

## Public checks without a solver license

Run this from the repository root with Python 3.13. An isolated environment keeps the project dependencies separate from other work.

```shell
python -m venv .venv
```

Activate the environment with the command for your shell.

```bash
source .venv/bin/activate
```

```powershell
.\.venv\Scripts\Activate.ps1
```

```shell
python -m pip install -e ".[dev]"
python -m pytest -q tests/test_mvp3_chronology.py tests/test_mvp3_s1i_refusal.py
```

The quick-start tests exercise calendar ordering, cumulative availability, independently checked fixture vectors, and refusal before solver entry. The normal project dependencies install the Gurobi Python package. The selected tests run offline with public fixtures and mocked native boundaries.

For an environment without the native solver package, use a fresh virtual environment and the setup pattern used by the [effective-data workflow](../.github/workflows/effective-data.yml).

```shell
python -m pip install "numpy>=2.1,<3" "pandas>=2.2,<3" "openpyxl>=3.1,<4" "pyomo==6.10.1" "pytest>=8,<10" "setuptools>=77" wheel pyyaml
python -m pip install --no-deps --no-build-isolation -e .
python -m pytest -q tests/test_mvp3_chronology.py tests/test_mvp3_s1i_refusal.py
```

## Licensed reproduction on NPAD

Reproduce an archived scientific case using its recorded source revision or packaged worker, normalized input bundle, case identity and resource settings. The chronological campaign used Python 3.13 and Gurobi 14.0.0. A valid license is needed for the owned compute process. Keep the license file and credentials outside the repository and shared artifacts. The scientific runs described in the article used Linux Slurm compute steps. Check the environment and package identity where the solver will run.

Start with the [data guide](../data/README.md) and [experiment catalogue](../experiments/README.md). An authorized operator prepares a fresh output location and performs the input-only check before deciding on submission. The [single-case recipe](mvp3_single_case_v2_manual_20261201.md), [policy recipe](mvp3_policy_manual_20261202.md) and [scale recipe](mvp3_sto_scale_manual_20261206.md) retain the account and package settings of their own attempts. Use their preserved receipts to interpret old runs. A new run needs its own reviewed settings, approval and output identity.

Keep the parent ledger for the same mode and input lineage when continuing a P0 search. A satisfied reference ends the search. The archived h215 STO/P0/K2 telemetry replication uses a narrowly scoped path pinned to its original STO K1 ledger and K2 inputs. It is an exception for comparing that run with the accepted K2 attempt. Use the [K2 replication recipe](mvp3_sto_k2_telemetry_manual_20261205.md) for its provenance.

## Analyze an existing terminal return offline

The [terminal post-processor](../scripts/postprocess_mvp3_return.py) verifies the archive digest and joins case metadata, Slurm accounting and available telemetry. It parses native Gurobi logs with GRBLogTools 4.0.1 under an offline native-import guard.

In the shell example, set `ARCHIVE` to the retained TGZ, `SHA256` to the recorded digest, `CASE` to its case directory name, `JOB_ID` to the Slurm identifier, and `NEW_OUTPUT` to a fresh analysis directory with an existing parent.

```bash
python -m pip install "gurobi-logtools==4.0.1"
python -B scripts/postprocess_mvp3_return.py --archive "$ARCHIVE" --sha256 "$SHA256" \
  --case "$CASE" --job "$JOB_ID" --output "$NEW_OUTPUT"
```

A scheduler success reports process completion. Use the independent validation and the solver status, bound and gap when deciding whether a scientific result can be interpreted. Preserve failed and censored attempts, including an OOM or timeout without a usable vector. For data coverage and measurement definitions, see the [evidence guide](mvp3_evidence.md).
