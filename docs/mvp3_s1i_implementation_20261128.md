# MVP3 S1-I: fourth penalty, physical activation and sequential K preparation

Date: 28 November 2026. Implementation branch: `codex/mvp3-s1i-20261128`,
based on PR167 head `1a794cfc8bf7655d2007926a4432271e39d5bae4`.
Local implementation and non-optimizing verification only. No push, remote PR
mutation, optimizer, license session, HPC action or merge is part of this work.

## Resulting behavior

`src.logic.mvp3_s1i.prepare_case` derives P0–P8/K1–K6 cases from a sealed neutral
v2 input in memory. It preserves the historical ModelData/ModelConfig fields and
their algebra-input identities. A separately sealed `mvp3_s1i` metadata extension
binds the original baseline, the transformed effective input, K1 candidate
references, cumulative availability, shipping coefficient, controls and current
implementation fingerprint. The effective provenance contains a matching marker.
The base-input hash alone does not identify the new mathematical formulation.
The reserved `s1i-` scenario namespace also detects removal of both extension
markers, preventing an accidental downgrade to the historical formulation.

New cases require the frozen scalable W, daily-factor, four-penalty assumptions.
Changed prices, probabilities, candidate handling factors, initial capacities or
other dominance assumptions fail before native construction. No industrial
minimum installation size or emergency binary is introduced.

The retained native extensive-form construction implements both DET and STO.
Opt-in S1-I adds period shipping exceedance at 45,000 BRL/t, separate dense
vectors, expected costs, cumulative bounds and the K1-reference candidate links
specified in S1-M. Shared investments are charged once. Legacy inputs without
the extension retain their hard-shipping equations and original cost names.

The links preserve an optimum under the documented frozen-coefficient dominance
argument, not every feasible incumbent of the historical unrestricted model.
Their coefficient is B/k_ref, independent of current K. Finite-precision physical
activation is independently checked on exported decisions. Static overflow and
bulk-handling conversion do not create physical static capacity.

## Independent validation and evidence boundaries

The original-unit validator reconstructs handling, stock, mass and monetary
components, including the new shipping component, from input and decision
vectors rather than native expressions. It independently accumulates source
availability for bounds and candidate links. Dense coverage is required for all
three physical excess families. Missing/duplicate records or wrong case/source
identity cannot establish a successful S1-I return.

The zero test uses the frozen absolute 1e-5 and relative 1e-8 tolerances against
zero, per scenario and component, on declared and reconstructed quantities.
Positive and negative residue accumulations are kept separate. Sparse omission
allowances do not apply. A small expected average cannot hide a local or scenario
shortage. Stock exposure and throughput remain in distinct physical units;
the new metrics do not report their mixed physical sum as a meaningful total.

The source-bound decision ledger processes only the next active P0/K return,
reruns validation, binds baseline continuity and stops each mode at its first
satisfactory return. It cannot continue that mode to a higher K. Different DET
and STO references remain different. Exhaustion at K6 and operational holds are
explicit. This is a decision ledger, **not** a job queue, admission token or
consumed-start manager; those remain S1-O responsibilities.

The S1-I solve entry points explicitly refuse execution before engine import or
license configuration. There is no admission switch in this implementation.
The new formulation cannot fall back to the historical Pyomo builder or be
exported as a historical baseline bundle. Preparation and symbolic construction
remain available for S1-Q controls, without calling an optimizer.

## PR167: observed status and recommendation

GitHub GET-only inspection on 28 November found
[PR167](https://github.com/unb-lamfo-or-ai-hpc/model-agrologistic/pull/167)
**open, Draft, unmerged**, with seven commits and 35 changed files. Its head is
`1a794cfc8bf7655d2007926a4432271e39d5bae4`, base `develop` is
`22fd493fd74f99320b9f2757d9c4927ffb7551bc`. GitHub reported mergeable/clean;
the head workflow query returned zero runs. Mergeability is not qualification
or merge permission. Remote CI remains withheld under the local-only scope.

**Recommendation: keep PR167 open in Draft.** It contains the effective-data,
native-policy, dense-vector and public-control foundations reused by S1-I, plus
the original v1/v2/v3 failure and v4 acceptance records. The new mathematical
specification does not make these foundations or their historical evidence
obsolete. Its tiny 32-control v4 cohort qualifies runtime `74ba024`, not S1-I.

Prefer the explicit dependency chain: finish review of PR167, obtain its own
merge approval when appropriate, then reconcile the separate S1-I increment.
No merge is proposed on the basis of absent CI. Alternatively, a later approved
consolidated PR could supersede PR167 after preserving all its changes and
receipts. Closing a PR does not delete its history, but closing it now would
remove the current integration/review path without a qualified replacement.
Neither closure nor any remote PR edit was performed here.

The local S1-I branch preserves PR167's branch/head. It is not a new published PR
and no PR number is invented. Historical qualification receipts are not rewritten
to match the new source fingerprint.

## Original data and custody

| Original | Frozen identity / treatment |
| --- | --- |
| Effective baseline v2 XLSX | SHA-256 `92698e05b869d67292cf7b080f56b43f7ccc93a27470b2eee559eadbeebd4a3d`; read-only |
| Warehouse registry v2 XLSX | SHA-256 `68b9933cc171541b151b7ea60c5d0501d5cecc01675819777af1ffefc11cbe7b`; read-only |
| Normalized v2 bundle | Manifest `4889bfee9928c86d91319edbbfca46c6be847f45898cae40f62f9b17c3861354`; seven original support files checked |
| h215 DET original input | `fed875c1d239fc0282eeaf5b8656ed6511facd328f81b926698863a9f3b2fd3b` |
| h215 STO original input | `b2f44950d3b6f9b5185e033a29993b6a0b94805543e09046c5d5c8603826be53` |

The full 18,086-row retained registry and selected h215 membership are unchanged;
membership is not investment activation. There is no renewed coordinate/site
audit. Frozen arcs/OSRM support are retained, not recomputed. Historical source
workbooks, original PDFs/ZIPs, old dirty checkout, claims and receipts are not
replaced by the in-memory derivative. No private agricultural rows, licenses or
raw startup text are copied into this implementation record.

This verifies frozen custody and transformation consistency, not live-source
consistency, empirical calibration, national coverage or industrial-demand
provenance. `source_consistency_certified` remains false. The originals remain
valid historical inputs; they do not acquire the fourth penalty retroactively.

## Verification and next step

Verification uses the existing venv313 interpreter, without installation or
environment changes. Tiny models are represented symbolically and vectors are
assigned by hand; no solver is imported or called. Real h215 checks prepare
contracts, identities and policy rows only, without allocating a native model.
Final inventories passed 150 guarded data/algebra/validation controls, 43 mocked
facade/admission controls and 21 CI-routing/barrier controls: **214 passed**, with
zero failures, errors or skips. Ruff and Git whitespace checks passed.

The [real-input receipt](evidence/mvp3_s1i_inputs_20261128.json) verifies h215 DET
and nine-scenario STO at K1/K6, plus the combined P8 policy-row assembly in both
modes: six input-only controls. All six K levels are covered by the tiny
symbolic/derivation tests; the real-data receipt does not claim six solved K
levels or a selected K_ref. Original prices/capacities, K1 references and input
identities remained intact. No native model was allocated.

See the [closeout evidence](evidence/mvp3_s1i_local_20261128.json) for source
fingerprints, XML digests, execution barriers and original-file preservation.
The new tests were added to the declared guarded test inventory; runtime changes
retain the normal scientific qualification route, without dispatching CI here.

S1-Q remains a separate numerical qualification. Production license capacity,
memory/telemetry, exact target runtime and finite human-only HPC admission are
not established by these local checks. There is no K_ref observation. No h215
optimization, retry, automatic follow-on, presentation or manuscript update.
