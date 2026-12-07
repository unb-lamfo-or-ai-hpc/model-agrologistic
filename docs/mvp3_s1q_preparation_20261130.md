# S1-Q preparation: public controls, analytical targets and withheld execution

Date: 30 November 2026. Scope: local preparation and non-optimizing checks.
This does not close numerical qualification or authorize a native run.

## Recovery observation

Local access resumed during read-only probes: PowerShell, Git and the existing
venv313 Python returned successfully. Earlier commands had high/intermittent
latency; some returned content when their read-only sessions were interrupted.
No root cause was established. No sandbox, permissions, package, environment,
license, machine setting or global process cleanup was changed to restore access.
See the [local access note](local_access_20261130.md).

## Prepared cohort

The new cohort contains **32 controls**, distinct from historical v4:

- Sixteen prospective native-positive controls: eight literal fixtures each
  evaluated in DET and nine-scenario equiprobable STO.
- Sixteen non-native controls: eight validator/integrity faults per mode.

They are built exclusively from public constants by
`scripts/s1q_public_controls.py`. There is no private input or population-file
argument. The two modes share the approved four penalty coefficients; candidates
retain zero base capacities and a 1,250 BRL/t installed-capacity cost. All rates,
daily-to-period conversions and shared investment accounting follow S1-M/S1-I.
The tiny candidate reference of 1 t is a public software fixture, not an
industrial minimum or an amendment to the original agricultural data.

| Prospective control | Analytical objective, BRL | Mechanism |
| --- | ---: | --- |
| zero_reference | 20 | Full service, zero physical excess; P8 policy assembly across two periods |
| shipping_overflow | 450,020 | 10 t shipping exceedance in an existing warehouse |
| reception_overflow | 450,020 | 10 t mandatory reception exceedance |
| static_overflow | 405,460 | 10 t end stock, 1 t physical capacity, 9 t static excess |
| carryover_shipping | 450,470 | Stock carried to a period with no new supply; shipping bound must use cumulative availability |
| shared_products | 450,020 | Two products share the single shipping limit |
| candidate_K1 | 361,270 | 1 t installed, 4 t reception and 4 t shipping excess |
| candidate_K2 | 6,310/3 | 5/3 t installed, no physical excess; shared investment charged once |

The same expected objectives hold for the nine identical public scenarios under
probability 1/9. Equal scenarios are deliberate accounting controls, not a
claim that the scientific STO input is deterministic. Fixed analytical targets
are separate from manually computed witness costs and symbolic objective checks.

For each tiny fixture, the balance fixes origin allocation. Unserved demand
costs 90,000 BRL/t, whereas extra shipping costs 45,000 plus 1 BRL/t delivery;
serving is cheaper in the relevant fixtures. Mandatory reception costs cannot
be avoided by simply leaving demand unserved. Candidate investment reduces
handling penalties until the bound or the 10/6 t service threshold is reached.
The static-only fixture has no demand/export outlet, so stock and static excess
follow directly from conservation. These arguments establish prospective toy
targets, not observed native certificates.

| Non-native control | Required result |
| --- | --- |
| closed_candidate | Reject operational vector |
| open_zero_static | Reject operation without installed static capacity |
| missing_shipping | Reject incomplete dense vectors even when the missing value is zero |
| duplicate_shipping | Reject duplicate vectors |
| wrong_case_identity | Reject relabelled return |
| changed_shipping_penalty | Reject before construction |
| positive_residue_sum | Primal checks pass, but accumulated positive residues are not zero |
| negative_residue_sum | Primal local tolerances do not allow negative accumulation to establish zero |

A rejected validator control is not native INFEASIBLE. Historical v4's six
expected infeasibilities are preserved unchanged; their labels are not copied
into this fourth-slack cohort.

## Current evidence and deliberately absent admission

The preparation verifier constructs analytical witnesses, checks independent
validation and seals an inert plan. The test suite also assigns those vectors
to the retained native constructor represented symbolically, checking linear
rows, objective and proposed size limits without a native engine.

The manifest explicitly records `execution_authorized=false`,
`native_worker_present=false` and `native_entrypoint=null`. Observed native
statuses/objectives remain null. The S1-I optimization refusal is unchanged.
There is no execution switch, optimizer call, license probe or claim consumption.
The package is reviewable preparation, **not an executable native capsule**.

Proposed limits for a future independently admitted public worker are 60 native
seconds per native-positive control, 2,700 seconds parent wall time, one sequential
worker, and at most 256 variables / 512 original linear rows / 64 indicators per
model. These are proposals, not inherited v4 authorizations. The scientific
28,800-second reference and native Method=-1/Threads=0 remain unchanged; MIPGap,
Seed and other native defaults must be audited, not silently overwritten.

Native admission and the actual worker still require separately reviewed source
and authorization before any engine import. That future package must bind all
literal fixtures and source hashes, preserve one owned-model disposal per
native control, independently validate the returned dense vectors, preserve
partial/failure receipts, prohibit retries and keep license selection child-only
without reading, hashing or copying license contents. None of this is inferred
from analytical witnesses or a successful preparation report.

## Preservation and continuation

The production S1-I source fingerprint remains
`f7e7d994e6f4eaa888148afd4bd6346b183d653e31e7b5b7dbb182da3b85003c`.
New preparation files live outside `src/logic`; no production admission or model
code was changed. The original v2 workbooks, input bundle, old qualification,
32 v4 records and consumed starts remain independent historical evidence.
PR167 stays open Draft, with no remote mutation or merge. No h215 solve,
HPC, publication, presentation or manuscript change occurs here.

The [preparation checkpoint](checkpoints/20261130_s1q_preparation.md) and
[local evidence](evidence/mvp3_s1q_preparation_20261130.json) report final counts
and artifact hashes. The next numerical step is not admitted by this document.
