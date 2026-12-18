# Sprint S9 — Agrologistic Dash research workbench

## Goal and scope

A researcher should be able to load an input snapshot, define a warehouse network, qualify its road data, configure and submit an experiment through the NPAD, then compare validated outcomes in a local Dash/Plotly application. The first release should work offline with accepted MVP3.0 results. The final pilot should complete the workflow with a small, explicitly approved case. S9 is a research interface for comparing alternatives and explaining trade-offs.

The existing geographic viewer in [src/visualization/app.py](../src/visualization/app.py) already has population, case, product, period and scenario filters. Reuse its geography and map adapters. The standalone h215 efficiency panel supplies the interaction baseline and frozen fixtures for scientific regression. The [SiloDSS benchmark](https://github.com/cvictorr2508/silodss/tree/main/benchmark) supplies the file-oriented workflow. The [CONAB Dash documentation](https://github.com/unb-lamfo-conab/data-platform-core/tree/HEAD/dash) supplies examples of navigation, source disclosures, maps and result exports. S9 uses the Agrologistic data, qualification and scientific rules. The prototype runs locally in the researcher's environment. Its software and documentation are in scope for the repository.

## Five tabs

| Tab | User workflow | Deliverable |
| --- | --- | --- |
| 1. Inputs | Select a frozen input snapshot or load the corresponding CSVs. Preview tables from the data and parameter workbooks, make small edits in allowed columns and validate. Report errors by table, row and field. | A versioned, downloadable input snapshot with original filenames and hashes, normalized tables, units and an edit log. |
| 2. Warehouse network | Select the count and members of the existing and candidate pools. Filter by geography and eligibility, review capacity-ranked candidate suggestions and allow explicit candidate substitutions. Show capacity and map changes before sealing. | A reproducible network definition with source snapshot, stable CDA identifiers, selection rule, roles, exclusions and physical capacity assumptions. |
| 3. Road network | Preview coverage, submit an approved OSRM request to NPAD or import a verified manual return. View required, reused, new and unresolved directed pairs. | A versioned SQLite road layer with data lineage, a coverage report and product-arc/connectivity qualification. |
| 4. Experiment | Choose DET or STO. For STO, specify scenario count, supply/demand multipliers and probabilities. Set enabled or disabled α and β values and the experimental K. Preview the configuration, model size and resource request. Review the manifest, then submit and track an approved job. | A sealed case, a Slurm receipt, a validated terminal result and the standard MVP3.0 telemetry and outputs bundle. |
| 5. Results and efficiency | Compare compatible results using mode, policy, population, product, period, scenario and region filters. Select a plan to inspect maps, physical quantities, investment, logistics costs, service, exports and penalties. | Linked Plotly figures, a comparison table and downloadable outputs, including bounds, validation and provenance. |

The intended policy discussion starts with three questions: Where does usable capacity enter the solution? Which shortages, queues or emergency capacity remain? What changes in cost or service when an admissible policy changes? Show the difference between eligible candidates, binary opening flags and installations with positive capacity. Expose analysis units and per-tab source details. Offer English by default, with Brazilian Portuguese and Spanish as selectable interface languages. Keep scientific identifiers stable and follow the repository's English documentation convention.

## Work packages and acceptance

### S9-A — Read-only application and results

Start with the already accepted h215 cases. Reuse the existing map definitions, result aggregations and S8 efficiency classifications. Add linked plots and tables with exports. Include the same investment, cost, service and penalty units as the outputs workbook. Report solver status and bounds separately from validated physical outcomes. Surface computational resources by phase, indicating where telemetry is unavailable.

Acceptance: the frozen h215 fixture reproduces the 16 unique vectors and the existing policy comparisons, including reuse links and inconclusive interval comparisons. The visible case identity, values and labels agree across the table, plots and export. Importing successful h300–h900 data is independent of this work package.

### S9-B — Inputs, catalogue and warehouse definition

Use a server-side draft and explicit save. Validate keys, dates and the monthly horizon, product and node relationships, coordinates, units, cost tables and scenario controls through the existing checks. Report supply and demand imbalances. Source-specific transforms preserve both the original file and its normalized interpretation. The input format uses the existing normalized bundle contract in [effective_baseline.py](../src/logic/effective_baseline.py).

Support the frozen warehouse registry and a user-provided SICARM export first. Qualify an optional direct fetch of the official download once its availability, schema and reuse conditions are confirmed. Save source URL, extraction date, file hash and schema, with a reviewed preview before accepting a newer snapshot. Add independent adapters for published supply and price series only after qualifying geography, products, units, reference period and, where applicable, price basis. [CONAB SICARM](https://www.gov.br/conab/pt-br/atuacao/armazenagem/saiba-mais-sobre-o-cadastro/sistema-de-cadastro-nacional-de-unidades-armazenadoras-sicarm/) · [CONAB Information Portal](https://portaldeinformacoes.conab.gov.br/) · [Proposed warehouse download](https://portaldeinformacoes.conab.gov.br/downloads/arquivos/ArmazensCadastrados.txt)

SICARM static capacity is a cadastral observation. The template keeps the approved reception and shipping factors and time units, expansion eligibility and bounds, and bulkification parameters as separately named model assumptions. Changes to these assumptions would form a separate methodological sensitivity. Existing/candidate classification is explicit. For the S8 extension template, preserve the frozen h500 membership and rank newly eligible candidates by descending static capacity with CDA as the tie-break. A manually changed set creates a new case identity. Identical coordinates trigger review without automatically merging CDAs.

Acceptance: unchanged inputs reproduce the frozen effective identity and the S8 selection order. A valid edit creates a fresh identity. Ambiguous or invalid rows are identified with a correction path. A failed or changed public download leaves the researcher able to work from an identified local snapshot.

### S9-C — OSRM, SQLite and NPAD handoff

Estimate directed coverage from node roles and coordinates, then reuse a distance only when endpoints and the graph, engine and profile match. Use the S8 OSRM workflow and its pinned graph assets, including Singularity for the road worker. Measure missing pairs on a compute node and validate graph identity, anchors, unreachable pairs and coverage. Key raw distances by lineage and preserve distinct role-specific endpoints. Apply selection by product and check connectivity separately before reporting the model input as ready. Recover validated files by SFTP with a manifest; a manually transferred bundle follows the same path.

The browser and Dash server run on the researcher's workstation. The local Dash process uses SSH via an approved host alias, with host-key verification and keys managed outside the application. The application calls fixed, versioned remote commands for stage, submit, status and collection. It sends typed manifests and files. The remote Slurm job owns the compute lifecycle without a browser or graphical session. Store the job ID durably with an immutable attempt and its case identity. A double click, connection loss or browser restart must resolve the existing receipt before any new submission. Initially use the established manual workflow plus a mock backend. The SSH path must satisfy the same contract. Keep staged inputs and outputs inside the project directory on the NPAD.

Acceptance: test the transport contract and restart behavior with fixtures. In the approved road pilot, demonstrate no duplicate submission, correct provenance, disjoint reuse and acquisition counts, and blocking of an unreachable or incomplete model network. Record the acquired roads before opening the optimizer path for that case. [NPAD tutorials](https://npad.ufrn.br/tutorials/)

### S9-D — Experiment definition and execution

Keep scientific configuration and the researcher's decision to submit separate. Validate finite changes and nonnegative adjusted quantities, scenario probability totals, time and product coverage, and supported research parameter values. Map DET through its existing single-path input. In STO, persist individual scenario and probability identities. Show α as an export ceiling and β as a domestic service floor using the model's product/scenario conventions. Distinguish a disabled control from a numeric zero. K multiplies the approved opening and expansion investment ceilings. The baseline may expose K=1–4 for S9's initial templates. A custom configuration belongs to a separate case and requires a supported manifest and appropriate comparisons.

Dispatch only through an existing qualified runner or a versioned wrapper that delegates to it. Match each manifest to the installed runner, inputs and license environment. Use the approved Gurobi runtime on the compute node. Keep the validated optimization.py and scientific drafts separate from this frontend. Keep any VSS/EVPI campaign as a separately identified option through its existing workflow, subject to comparability of RP, EV, EEV and WS. The initial end-to-end pilot is a bounded, approved case. Determine an appropriate resource envelope before submission. Distinguish scheduler completion, a usable solver incumbent, independent validation, and a certified optimum or infeasibility. Preserve time-limited or failed attempts as such.

Acceptance: round-trip a reference configuration through the UI and runner, then verify one explicitly approved pilot from submission through collection. Record times by phase, declared and observed threads where available, memory, gap milestones and independently validated outcomes. A completed Slurm job with a missing or rejected result never enters the default comparison.

### S9-E — Integrated policy analysis and research handoff

Reuse the MVP3.0 outputs schema and objective reconciliation. Show investment, operating costs and artificial penalties in separate fields, plus the reconciled penalized objective. Compare policies only in their compatible menus, retaining original mode, K, scale, inputs, scenario set and validation. Show controlled cross-population comparisons as such. Display point classifications and available numerical envelopes. Robust dominance requires an interval-based comparison on matching criteria after admissibility. Overlapping intervals leave unresolved pairs. Describe the frontier as observed over approved cases and retain the provenance of reused vectors.

Acceptance: the user can reopen a saved analysis after restart, select and explain an admissible alternative, inspect its installed capacity and exports, reproduce the observed comparisons and download the source table and artifacts. Deliver a short guide and a local demo.

## Delivery order

1. This draft PR records the Sprint and its scope for review.
2. Deliver S9-A first, then S9-B and offline manifests for S9-C/D. These steps can use frozen inputs and evidence while the S8 jobs continue.
3. Qualify the SSH/Slurm transport and OSRM handoff before the first optimizer pilot. Build the dashboards and comparison logic offline while compute receipts are pending.
4. Complete S9-D/E on the returned pilot. If a source or remote connection is unavailable, use the documented manual import/collection path and report which direct integration remains unverified.

Use checkpoints at the end of the offline prototype, road qualification and end-to-end pilot. NPAD access, source qualification and queue times determine the schedule of integration testing. S8's h500/K1 and h600–h900 routing results remain separate evidence inputs to S9. The S9 implementation begins after the researcher's requested pause.
