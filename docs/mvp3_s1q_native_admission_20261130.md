# S1-Q native public admission and worker preparation — 30 November 2026

The researcher authorized preparation and local checks, expressly excluding
optimization, HPC and merge. This document prepares an executable public
software capsule; it does not authorize its execution or certify native results.
The earlier inert preparation packet and its historical evidence remain intact.

## Closed admission

`src/logic/s1q_public_admission.py` admits only the exact 16 literal public
fixtures in `scripts/s1q_public_controls.py`, with the separate 60-second public
profile and an active worker-local lease. It compares complete configuration,
input and metadata identities. The internally cached literal catalogue is keyed
by the current implementation fingerprint and rebuilt after source drift.
Markers, seals, arbitrary private inputs, a copied solver configuration or an
expired/nested lease do not suffice. DET embedding is checked against its
original DET context. The generic facade and ordinary scientific S1-I execution
remain withheld. The historical public S1 controls retain their own admission.

The capsule contains current working-tree bytes, including uncommitted S1-I
and S1-Q implementation. Its fingerprint is **not** the remote PR167 commit.
Old run hashes and acceptance records are not relabelled as new qualification.

## Finite public worker

`scripts/qualify_s1q_native.py` provides `prepare`, `check`, `execute`, `collect`
and an owned-child-only `worker` action. Preparation, checking and collection
install a no-solver barrier. Preparation checks all 32 analytical/validator
assertions, copies the complete Python source inventory and pins the plan.
Use the capsule's own script for every subsequent action.

The cohort comprises **16 prospective native models** (eight per mode) and
**16 non-native validator guards**. STO uses nine identical public scenarios
solely for accounting checks; it provides no agricultural uncertainty evidence.
The guard controls are never labelled native infeasible solves.

| Limit | Public software capsule |
|---|---:|
| Sequential workers | 1 |
| Maximum native models / optimize calls | 16 / 16 |
| Native TimeLimit per model | 60 seconds |
| Parent wall timeout | 2,700 seconds |
| Variables per model | 256 |
| Linear constraints per model | 512 |
| Indicator/general constraints per model | 64 |
| Method / Threads | -1 / 0 |

MIPGap, Seed, presolve and other search settings remain native defaults.
The scientific 28,800-second profile is unchanged. Actual matrix limits are
read before optimization, not only from symbolic test estimates. The worker
checks Gurobi 14.0.0, audits non-connection parameter defaults, extracts full
vectors, disposes each owned model and its owned environment, and rechecks
source/engine bytes. Acceptance requires native optimal status, the independent
analytical objective, dense coverage and independent physical/cost validation.
Positive and negative aggregate residue guards remain separate.

The launcher pins an explicit license **path**, sets `GRB_LICENSE_FILE` only in
the owned child environment, and never reads, hashes or copies license contents.
Raw startup output, exception messages and tracebacks are suppressed. Failure
receipts retain phase, control ID, safe exception class/code and completed
control receipts. They do not include credentials or raw exception text.

An exclusive `started.json` consumes the claim before spawning the child.
An exclusive `worker-started.json` rejects a second worker. Parent PID, nonce
digest, plan digest and child license selection are checked before native import.
Timeout terminates only the launcher-owned child. No automatic retry, sweep,
scientific K sequence, private input interface or scheduler interface exists.
Failure, timeout or interrupted-parent evidence must be inspected; never delete
the start receipt or reuse a consumed/ambiguous claim.

## Prepared capsule

- Local directory: `tmp/s1q-native-20261130-v1`.
- Plan SHA-256:
  `23d27bb7d79ff8476930660ef18a92e428e9ed207f6941ed861016bfa5cddeb3`.
- Implementation fingerprint:
  `2150e63a74c734ec8063f33a27c2752f698aa16df05fd963c318134fcedfc09d`.
- `execution_authorized=false`; no start, native result or terminal receipt
  should exist before a separately authorized execution.

The earlier S1-Q JSON packet describes its earlier source and remains historical.
The new capsule's 32 preparation assertions are software checks, not 32 solves.
The final local regression passed 399 unique tests (348 pure checks and
51 mocked worker/launcher/facade checks), zero failures/errors/skips and zero
native import/forbidden execution attempts. Ruff and targeted whitespace checks
passed. The 21 CI-routing tests passed again after test-inventory registration
and are not double-counted. Source/custody hashes are recorded in the
[new evidence](evidence/mvp3_s1q_native_admission_20261130.json).

## Operator commands

Use the existing venv313 Python. In PowerShell at the existing worktree, set
`$agroPython` to that interpreter and `$agroClaim` to the absolute prepared
capsule directory; these are ordinary script variables, not license environment
changes. The complete machine-specific commands are also supplied in chat.

```powershell
$agroWorker = Join-Path $agroClaim 'source\scripts\qualify_s1q_native.py'
$agroPlan = '23d27bb7d79ff8476930660ef18a92e428e9ed207f6941ed861016bfa5cddeb3'

# Safe verification; no optimizer or license startup.
& $agroPython -X utf8 -B -I $agroWorker check --claim $agroClaim --plan-sha256 $agroPlan
```

Only **after a separate explicit authorization** for this exact capsule:

```powershell
& $agroPython -X utf8 -B -I $agroWorker execute --claim $agroClaim --plan-sha256 $agroPlan --ack S1Q_PUBLIC_ONLY_16_NATIVE_16_GUARDS_ONCE_NO_H215_HPC_MERGE

# Read-only evidence collection, including after a rejected/timeout execution.
& $agroPython -X utf8 -B -I $agroWorker collect --claim $agroClaim --plan-sha256 $agroPlan
```

Execute once only. A failed check must stop progression to execute. A missing
terminal receipt after `started.json` is an ambiguous consumed attempt, not
permission to restart. Preparation never changes the parent's/user's/machine's
license variable. These commands do not authorize h215, HPC or merge.

## Dependencies and preserved evidence

PR167 remains the integration foundation, open Draft and unmerged at head
`1a794cfc8bf7655d2007926a4432271e39d5bae4`, based on develop `22fd493`.
Keep it open; no Ready/close/merge action was performed. The local S1-I/S1-Q
working changes are not yet incorporated into that remote PR.

All eight supplied original files, the normalized-v2 manifest/support files and
the five original public v1–v4 evidence/archive files retain their verified
hashes. No original agricultural data are copied into the public capsule.
The K=1,2,3,4,5,6 per-mode stop-at-first-valid-witness scientific protocol is
unchanged and unexecuted. Native public acceptance, scientific execution and
any subsequent merge remain separate gates.
