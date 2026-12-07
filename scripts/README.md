# Research script entry points

Read the [reproduction guide](../docs/mvp3_reproduction.md) before choosing an entry point. Run commands from the repository root unless the package instructions specify a staged working directory.

| Stage | Entry point | Requirements and outputs |
| --- | --- | --- |
| Check a scientific input bundle | [`check_mvp3_s1i.py`](check_mvp3_s1i.py) and [`qualify_mvp3_h300.py`](qualify_mvp3_h300.py) | Check the original registry, bundle and corresponding case identities. These preflights have an input-only scope. |
| Run a chronological h215 reference case | [`run_mvp3_single_case.py`](run_mvp3_single_case.py) and [`npad_mvp3_single_case.sh`](npad_mvp3_single_case.sh) | One explicit case in a licensed compute step, with any required preceding ledger. Uses a fresh request and output directory. |
| Run a policy case or defined scale case | [`run_mvp3_policy_case.py`](run_mvp3_policy_case.py), [`run_mvp3_beta_frontier.py`](run_mvp3_beta_frontier.py) and [`run_mvp3_scale_case.py`](run_mvp3_scale_case.py) | Use the case-specific check and manual receipt steps in the [experiment catalogue](../experiments/README.md). |
| Post-process an archived return | [`postprocess_mvp3_return.py`](postprocess_mvp3_return.py) and [`summarize_mvp3_resources.py`](summarize_mvp3_resources.py) | Verify the archive identity, parse the log with GRBLogTools, and summarize phase, status, gap and memory observations. Runs offline. |
| Reconstruct published evidence | [`synthesize_mvp3_a1_a5.py`](synthesize_mvp3_a1_a5.py), [`report_mvp3_a1_a5.py`](report_mvp3_a1_a5.py) and [`collect_mvp3_editorial_resources.py`](collect_mvp3_editorial_resources.py) | Read preserved artifacts and produce tabular evidence. The [versioned summaries](../docs/mvp3_evidence.md) identify the accepted coverage. |
| Assemble and build the manuscript | [`assemble_mvp3_editorial.py`](assemble_mvp3_editorial.py) and [`build_author_review.py`](build_author_review.py) | Assemble the reviewed LaTeX sources and verify the public document bundle. See the [manuscript guide](../manuscript/README.md). |

Many scripts reproduce earlier software qualification and solver campaigns. Their source revisions, input families and resource assumptions belong to the original run records. The [historical benchmark guide](../benchmark/README.md) and [project record index](../PROJECT_STATE.md) identify those contexts.
