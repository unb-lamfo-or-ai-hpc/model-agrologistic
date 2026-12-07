"""Write the review supplement resource tables from the frozen resource receipt."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def table(rows, caption, label, columns):
    lines = [
        r"\begin{table}[p]",
        r"\centering\small",
        rf"\caption{{{caption}}}",
        rf"\label{{{label}}}",
        r"\begin{tabular}{" + "l" + "r" * len(columns) + "}",
        r"\toprule",
        "Case & " + " & ".join(title for title, _ in columns) + r"\\",
        r"\midrule",
    ]
    for record in rows:
        mode, profile, capacity = record["case"].split("/", 2)
        cells = [f"{mode.upper()}/{profile}/{capacity}"]
        for _, key in columns:
            value = record[key]
            cell = (
                "--"
                if value is None
                else f"{value:.2f}"
                if isinstance(value, float)
                else str(value)
            )
            if key.endswith("_observed_s"):
                if record[key.replace("_observed_s", "_basis")] == "terminal_certificate":
                    cell += r"\textsuperscript{*}"
            cells.append(cell)
        lines.append(" & ".join(cells) + r"\\")
    return "\n".join([*lines, r"\bottomrule", r"\end{tabular}", r"\end{table}"])


def main():
    path = ROOT / "docs/evidence/mvp3_resources_20261205/h215_run_resources.json"
    rows = json.loads(path.read_bytes())
    panels = [
        table(
            rows,
            "Application phase times at h215, in seconds. Pre-native and post-native "
            "windows include other columns. The OOM attempt ended during optimization.",
            "tab:mvp3-phase-times",
            [
                ("Load", "input_load_s"),
                ("Pre-native", "pre_native_s_includes_build"),
                ("Build", "model_build_s"),
                ("Optimize", "optimization_wall_s"),
                ("Extract", "result_extraction_s"),
                ("Post-native", "post_native_to_collected_s_includes_extraction"),
                ("App. clock", "worker_elapsed_s"),
            ],
        ),
        table(
            rows,
            "Native h215 times in seconds. The asterisk denotes terminal certification "
            "of a gap threshold. The four milestones use the gap of the scalar objective.",
            "tab:mvp3-gap-times",
            [
                ("Presolve", "presolve_reported_s"),
                ("Root", "root_reported_s"),
                (r"10\%", "Q10_observed_s"),
                (r"5\%", "Q05_observed_s"),
                (r"1\%", "Q01_observed_s"),
                (r"0.01\%", "Q001_observed_s"),
                ("Runtime", "optimization_native_s"),
            ],
        ),
        table(
            rows,
            "h215 resources. Elapsed time is in seconds, Slurm step MaxRSS in GiB "
            "and Gurobi peak memory in decimal GB. Threads are the final native count.",
            "tab:mvp3-resource-use",
            [
                ("Job", "job"),
                ("Elapsed", "slurm_elapsed_s"),
                ("ReqMem", "slurm_requested_memory"),
                ("Threads", "gurobi_threads_final"),
                ("Barrier", "gurobi_barrier_threads"),
                ("MaxRSS", "slurm_step_MaxRSS_GiB"),
                ("Solver GB", "gurobi_peak_memory_decimal_GB"),
            ],
        ),
    ]
    target = ROOT / "manuscript/mvp3-review/mvp3-resource-tables.tex"
    target.write_text("\n\n".join(panels) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
