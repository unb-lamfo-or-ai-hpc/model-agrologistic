# S1-Q local return and human-only NPAD qualification — 30 November 2026

## Local finding and disposition

The operator executed the prepared Windows claim once. The original terminal
receipt remains `rejected`, consumed, with worker return code 0, parent
`ValueError`, no worker-failure receipt and elapsed wall time 95.8320577 seconds.
The worker completed all 32 controls and disposed its owned environment.

The collector incorrectly compared Python dictionaries directly after JSON
serialization. Eight guard diagnostics contain nested tuples in
`mathematical_contract.penalty_vector`; JSON restores lists. Their complete
serialized bytes agree with freshly reconstructed diagnostics. The native
receipts, plan, source, Python and engine fingerprints match.

An independent **read-only** audit revalidated all 16 native results and all
16 validator controls. It preserved the original terminal and all claim bytes,
producing [a separate acceptance certificate](evidence/mvp3_s1q_local_return_audit_20261130.json).
All 16 native controls are optimal with their expected analytical objectives,
independently accepted full vectors/costs, default-parameter readback and one
disposed model each. Gurobi 14.0.0 was actually loaded; 181 non-connection
parameters were audited per model. No new optimization was necessary.

The original claim, including its frozen runtime and 32 original receipts, is
also preserved in `evidence/mvp3_s1q_local_v1_originals_20261130.zip` (99 files),
SHA-256 `58b41188fd796189965172fd72acff2d5c9d7314585444b8d01f793910ab5a4c`.
Never overwrite its source, terminal or start receipts, and never execute it again.

The current collector compares complete canonical JSON bytes. This changes only
serialization handling; it does not weaken vector/cost checks, numerical
tolerances, native-status requirements or the admitted public cohort. Regression
tests exercise the full mocked worker -> JSON -> collector boundary and reject
a semantically modified diagnostic even when its receipt digest is recomputed.

The local existing `venv313` has Python 3.13.15 and gurobipy 14.0.0. A new
`venv313_g14` local environment is unnecessary for this failure. No environment
was created or modified. On NPAD, `/home/vrrcelestino/venv313_g14` was reported
cloned and verified on 20 November; that historical report requires fresh
inspection, not a repeated clone or installation.

## Current scope and order

The researcher clarified that NPAD execution requires their intervention and
requested prepared commands whenever possible. No agent SSH/NPAD connection,
job submission, release or cancellation is performed. The steps below are
human-only; the compute submission is a separate operator action after review.
There is no h215/scientific execution, merge or automatic follow-on.

1. Inspect installed metadata in the existing NPAD environment, with no engine,
   license session or scheduler submission.
2. Verify the public source bundle, prepare its NEW Linux claim and compare the
   resulting plan against the pinned expected plan. Do not reuse the Windows claim.
3. Inspect current account/partition/QOS eligibility and run scheduler test-only
   admission. Do not infer quota or permission from historical settings.
4. Following the operator's explicit decision, submit exactly one held public
   compute job, retain its job ID, then release it manually once.
5. Collect original Slurm and worker evidence. Accept only all 32 controls with
   complete receipts; scheduler success alone does not close S1-Q.

S1-O preparation follows target qualification. S2-A and its per-mode K=1..6
stop-at-first-valid-witness protocol remain blocked by their separate scientific
execution gate. Tiny candidate_K2 controls establish no real-data K_ref.

## Prepared public source bundle

Local artifact: `tmp/s1q-npad-public-20261130-v1.zip`.

- Archive SHA-256:
  `d67c8b37601eef044d0d849cff633d36df2e157b3d1821bc8dff5c8a3b7cd243`.
- Expected Linux plan SHA-256:
  `bc6a59dfa13c6a8218cd2844258e1ab52ffb3bfe01b6db61ca99d3978bec068e`.
- Scientific implementation fingerprint remains
  `2150e63a74c734ec8063f33a27c2752f698aa16df05fd963c318134fcedfc09d`;
  only operational scripts changed. The new plan binds those changed scripts.
- 60 runtime Python files plus metadata-probe and public job scripts; no private
  input or license content. Preparation passed its 32 assertions without a solver.
- One job, one sequential worker, 16 models, 60 seconds per model, 2,700-second
  parent watchdog. Allocation: 4 CPUs, 4 GiB, 46 minutes including cleanup margin.
- Linux execution requires a numeric Slurm compute step, exactly four allocated
  CPUs and affinity within that allocation; login/batch-only/unbound starts fail
  before engine import. Algorithmic defaults, Method=-1 and Threads=0 remain.
- No NPAD metadata, quota, submission or numerical receipt has been received for
  this new package. `execution_authorized=false` is retained in the prepared plan.

The preview pins only the existing historical Linux license **path**. If that
path or the environment is no longer appropriate, stop and prepare a revised
reviewed plan; never edit a prepared plan or expose license contents.

## Commands: metadata first, in the existing NPAD login session

This first command needs no transferred artifact and opens no native engine:

```bash
/home/vrrcelestino/venv313_g14/bin/python -I -B - <<'PY'
import importlib.metadata as md
import json
import sys
packages = {}
for name in ('gurobipy', 'numpy', 'pandas', 'openpyxl', 'PyYAML', 'psutil'):
    try:
        packages[name] = md.version(name)
    except md.PackageNotFoundError:
        packages[name] = None
print(json.dumps({'python': sys.version, 'prefix': sys.prefix, 'packages': packages,
                  'optimizer_called': False, 'native_engine_imported': False}))
PY
```

Return this output before compute admission. A missing interpreter/package or
wrong version is a diagnostic outcome, not permission to install or clone.

## Commands: stage and prepare, after metadata acceptance

Transfer the ZIP to the existing audit directory using the operator's normal
connection. No remote Git checkout/pull/push or publication is required. In
that existing NPAD session:

```bash
set -euo pipefail
agroBase=/home/vrrcelestino/model-agrologistic-hygiene-audit
agroPython=/home/vrrcelestino/venv313_g14/bin/python
agroZip="$agroBase/s1q-npad-public-20261130-v1.zip"
agroStage="$agroBase/.mvp3-s1q-public-source-20261130-v1"
agroClaim="$agroBase/.mvp3-s1q-public-20261130-v1"
agroPlan=bc6a59dfa13c6a8218cd2844258e1ab52ffb3bfe01b6db61ca99d3978bec068e
test -x "$agroPython"
test ! -e "$agroStage" && test ! -L "$agroStage"
test ! -e "$agroClaim" && test ! -L "$agroClaim"
printf '%s  %s\n' d67c8b37601eef044d0d849cff633d36df2e157b3d1821bc8dff5c8a3b7cd243 "$agroZip" | sha256sum --strict -c -
mkdir -- "$agroStage"
"$agroPython" -I -B -m zipfile -e "$agroZip" "$agroStage"
"$agroPython" -I -B "$agroStage/scripts/check_s1q_environment.py" \
    --expected-prefix /home/vrrcelestino/venv313_g14 --output "$agroStage/environment.json"
"$agroPython" -X utf8 -B -I "$agroStage/scripts/qualify_s1q_native.py" prepare \
    --output "$agroClaim" --license-file /home/vrrcelestino/model-agrologistic/secrets/gurobi.lic
printf '%s  %s\n' "$agroPlan" "$agroClaim/plan.json" | sha256sum --strict -c -
"$agroPython" -X utf8 -B -I "$agroClaim/source/scripts/qualify_s1q_native.py" check \
    --claim "$agroClaim" --plan-sha256 "$agroPlan"
bash -n "$agroStage/scripts/npad_s1q_public_job.sh"
```

Existing staging/claim paths are preserved and inspected; do not remove or
overwrite them to make these commands pass. Preparation opens no license session.

## Commands: scheduler review and single human submission

Read current policy without submitting a job:

```bash
sacctmgr -nP show assoc where user="$USER" format=Cluster,Account,Partition,QOS,DefaultQOS
sinfo -h -o '%P|%a|%l|%D'
```

Set the following ordinary shell variables from the fresh accepted policy
output: `agroAccount`, `agroPartition`, `agroQos`. They are deliberately not
filled from historical settings. With the preceding stage variables still set:

```bash
: "${agroAccount:?Select a currently eligible account}"
: "${agroPartition:?Select a currently eligible partition}"
: "${agroQos:?Select a currently eligible QOS}"
sbatch --test-only --account="$agroAccount" --partition="$agroPartition" --qos="$agroQos" \
    "$agroStage/scripts/npad_s1q_public_job.sh" "$agroClaim" "$agroPlan"
```

Only following a successful review and the operator's explicit execution
decision, submit this public package **once**:

```bash
# The exclusive intent consumes the submission opportunity before sbatch.
"$agroPython" -I -B - "$agroClaim" "$agroPlan" <<'PY'
import json, pathlib, sys
with (pathlib.Path(sys.argv[1])/'submission-intent.json').open('x') as stream:
    json.dump({'plan_sha256': sys.argv[2], 'new_jobs': 1, 'automatic_retry': False}, stream)
PY
(set -o noclobber
 sbatch --parsable --hold --account="$agroAccount" --partition="$agroPartition" --qos="$agroQos" \
    --output="$agroClaim/slurm-%j.out" --error="$agroClaim/slurm-%j.err" \
    "$agroStage/scripts/npad_s1q_public_job.sh" "$agroClaim" "$agroPlan" \
    > "$agroClaim/submission.stdout" 2> "$agroClaim/submission.stderr")
agroJob=$(cut -d';' -f1 "$agroClaim/submission.stdout")
[[ "$agroJob" =~ ^[0-9]+$ ]]
(set -o noclobber; printf '%s\n' "$agroJob" > "$agroClaim/job-id.txt")
printf 'HELD_PUBLIC_JOB=%s; inspect before the single manual release\n' "$agroJob"
```

Inspect the held job and request/allocation first (`scontrol show job "$agroJob"`).
Then release manually once, retaining its receipt:

```bash
(set -o noclobber; : > "$agroClaim/release-intent.txt")
(set -o noclobber; scontrol release "$agroJob" \
    > "$agroClaim/release.stdout" 2> "$agroClaim/release.stderr")
```

An ambiguous submission/release stops the procedure; inspect existing records
instead of repeating it. The job contains no submission, array or retry command.

## Commands: collect existing evidence

```bash
sacct -j "$agroJob" --parsable2 --format=JobIDRaw,State,ElapsedRaw,ExitCode,AllocCPUS,ReqMem,MaxRSS,NodeList
"$agroPython" -X utf8 -B -I "$agroClaim/source/scripts/qualify_s1q_native.py" collect \
    --claim "$agroClaim" --plan-sha256 "$agroPlan"
```

Collection must wait for terminal receipts. Preserve partial/error output.
Do not infer numerical or environment acceptance from scheduler completion.
No actual NPAD job was submitted or released during this preparation.
