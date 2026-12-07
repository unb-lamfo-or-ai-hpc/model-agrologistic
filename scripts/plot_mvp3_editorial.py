"""Render the accepted chronological h215 exhibits for the article and supplement."""

import argparse
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
from matplotlib.colors import ListedColormap
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / "docs/evidence/mvp3_a1_a5_20261203"
INK = "#20384c"
COLORS = {"P0": "#235a82", "P1": "#287456", "P2": "#287456", "P3": "#ac571e", "P4": "#93385c"}
ORDER = ["P0/K1", "P0/K2", "P0/K3", "P0/K4", "P1/K1", "P2/K1", "P3/K4", "P4/K4"]
POLICIES = ["P0", "P3", "P4"]
LABEL = {"P0": "Reference", "P3": "60% ceiling", "P4": "50% ceiling"}


def save(fig, directory, name):
    for suffix in ("pdf", "png"):
        fig.savefig(directory / f"{name}.{suffix}", dpi=260, bbox_inches="tight")
    plt.close(fig)


def disposition(directory):
    source = pd.read_csv(EVIDENCE / "A1_horizon_product_scenario.csv")
    source = source[(source.K == 4) & source.profile.isin(POLICIES)]
    cols = ["served_t", "export_t", "final_stock_t"]
    values = source.groupby(["mode", "product", "profile"])[cols].mean() / 1e6
    fig, axes = plt.subplots(4, 3, figsize=(8.0, 5.55), sharex="col")
    titles = ["Domestic delivery", "Exports", "Terminal stock"]
    for j, (col, title) in enumerate(zip(cols, titles, strict=True)):
        axes[0, j].set_title(title, loc="left", fontweight="bold")
        for i, (mode, product) in enumerate(
            [(m, p) for m in ["det", "sto"] for p in ["Soja", "Milho"]]
        ):
            ax = axes[i, j]
            data = values.loc[mode, product].reindex(POLICIES)
            ax.barh(
                list(LABEL.values()), data[col], color=[COLORS[p] for p in POLICIES], height=0.58
            )
            ax.set_ylim(2.5, -0.5)
            for row, val in enumerate(data[col]):
                label = "<0.1" if 0 < val < 0.05 else f"{val:.1f}"
                ax.text(val + values[col].max() * 0.024, row, label, va="center", fontsize=8)
            ax.set_xlim(0, values[col].max() * 1.23)
            ax.grid(axis="y", visible=False)
            ax.tick_params(axis="y", length=0, labelleft=j == 0)
            if j == 0:
                name = "Soybean" if product == "Soja" else "Maize"
                ax.set_ylabel(f"{mode.upper()}\n{name}", labelpad=10, fontweight="bold")
            if i == 3:
                ax.set_xlabel("Million tonnes")
    sns.despine(fig=fig, left=True)
    fig.subplots_adjust(left=0.21, right=0.98, top=0.93, bottom=0.13, hspace=0.36, wspace=0.25)
    save(fig, directory, "mvp3_grain_disposition")


def stock_paths(directory):
    rows = pd.read_csv(EVIDENCE / "A2_monthly_product_scenario.csv", parse_dates=["period"])
    rows = rows[(rows.K == 4) & rows.profile.isin(POLICIES)]
    grouped = (
        rows.groupby(["mode", "product", "profile", "period"]).stock_t.agg(["mean", "min", "max"])
        / 1e6
    )
    fig, axes = plt.subplots(2, 2, figsize=(8.1, 4.8), sharex=True, sharey="row")
    for i, product in enumerate(["Soja", "Milho"]):
        for j, mode in enumerate(["det", "sto"]):
            ax = axes[i, j]
            for profile in POLICIES:
                data = grouped.loc[mode, product, profile]
                sns.lineplot(x=data.index, y=data["mean"], ax=ax, color=COLORS[profile], lw=1.65)
                if mode == "sto":
                    ax.fill_between(
                        data.index,
                        data["min"],
                        data["max"],
                        color=COLORS[profile],
                        alpha=0.105,
                        linewidth=0,
                    )
            name = "Soybean" if product == "Soja" else "Maize"
            ax.set_title(f"{mode.upper()}  |  {name}", loc="left", fontweight="bold")
            ax.set_ylabel("Million tonnes" if j == 0 else "")
            ax.set_xlabel("")
            upper = grouped.xs(product, level="product")["max"].max()
            ax.set_ylim(0, upper * 1.07)
            ax.set_xlim(pd.Timestamp("2021-01-01"), pd.Timestamp("2025-12-15"))
            ax.xaxis.set_major_locator(mdates.YearLocator())
            ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
    handles = [Line2D([], [], color=COLORS[p], label=LABEL[p], lw=2) for p in POLICIES]
    fig.legend(handles=handles, loc="lower center", ncol=3, frameon=False)
    sns.despine(fig=fig)
    fig.subplots_adjust(bottom=0.18, hspace=0.26, wspace=0.14)
    save(fig, directory, "mvp3_monthly_stock")


def menu_plots(directory):
    records = pd.read_csv(EVIDENCE / "A5_coordinates_intervals.csv").set_index("case")
    menus = json.loads((EVIDENCE / "robust_policy_menus.json").read_bytes())
    by = {(m["mode"], m["target_profile"]): m for m in menus}
    fig, axes = plt.subplots(
        2, 2, figsize=(8.1, 6.15), gridspec_kw={"width_ratios": [1, 0.9]}, sharex="col"
    )
    for i, mode in enumerate(["det", "sto"]):
        for j, name in enumerate(ORDER):
            case = f"{mode}/{name}"
            row = records.loc[case]
            color = COLORS[row.profile]
            open_symbol = bool(by[mode, "P0"]["robustly_dominated_by"][case])
            axes[i, 0].scatter(
                row.economic_cost_BRL / 1e9,
                row.aggregate_service_ratio * 100,
                s=42,
                facecolor="white" if open_symbol else color,
                edgecolor=color,
                linewidth=1.25,
                zorder=3,
            )
            offset = (-4, -12) if name in {"P0/K3", "P4/K4"} else (4, 5)
            axes[i, 0].annotate(
                name,
                (row.economic_cost_BRL / 1e9, row.aggregate_service_ratio * 100),
                xytext=offset,
                textcoords="offset points",
                fontsize=7.6,
                ha="right" if offset[0] < 0 else "left",
            )
            axes[i, 1].scatter(row.capacity_penalty_BRL / 1e9, j, color=color, s=32, zorder=3)
        axes[i, 0].set_title(f"{mode.upper()}  |  Cost and service", loc="left", fontweight="bold")
        axes[i, 0].set(ylim=(89, 101.4), xlim=(375, 437), ylabel="Domestic service (%)")
        axes[i, 1].set_title(f"{mode.upper()}  |  Capacity penalty", loc="left", fontweight="bold")
        axes[i, 1].set_xscale("symlog", linthresh=1)
        axes[i, 1].set(
            yticks=range(len(ORDER)),
            yticklabels=ORDER,
            ylim=(7.65, -0.65),
            xlim=(-0.08, 75000),
            xticks=[0, 10, 100, 1000, 10000],
        )
        axes[i, 1].set_xticklabels(["0", "10", "100", "1,000", "10,000"])
    axes[1, 0].set_xlabel("Economic cost (billion BRL)")
    axes[1, 1].set_xlabel("Capacity penalty (billion BRL)")
    legend = [
        Line2D(
            [],
            [],
            marker="o",
            ls="",
            color=INK,
            markerfacecolor="white",
            label="Certified dominated",
        ),
        Line2D([], [], marker="o", ls="", color=INK, label="Retained after screening"),
    ]
    fig.legend(handles=legend, loc="lower center", ncol=2, frameon=False)
    sns.despine(fig=fig)
    fig.subplots_adjust(bottom=0.16, hspace=0.32, wspace=0.34)
    save(fig, directory, "mvp3_observed_policy_menu")

    palette = ["#e8edf0", "#3b718e", "#ba6638"]
    fig, axes = plt.subplots(1, 2, figsize=(8.3, 4.1), sharey=True)
    for ax, mode in zip(axes, ["det", "sto"], strict=True):
        table = []
        for profile in [f"P{i}" for i in range(9)]:
            menu = by[mode, profile]
            table.append(
                [
                    0
                    if f"{mode}/{n}" not in menu["admissible_observed_vectors"]
                    else 2
                    if menu["robustly_dominated_by"][f"{mode}/{n}"]
                    else 1
                    for n in ORDER
                ]
            )
        sns.heatmap(
            table,
            ax=ax,
            cmap=ListedColormap(palette),
            vmin=0,
            vmax=2,
            cbar=False,
            linewidths=0.6,
            linecolor="white",
            xticklabels=ORDER,
            yticklabels=[f"P{i}" for i in range(9)],
        )
        ax.set_title(mode.upper(), loc="left", fontweight="bold")
        ax.set_xlabel("Observed vector (source policy / K)")
        ax.tick_params(axis="x", rotation=45, length=0)
        ax.tick_params(axis="y", rotation=0, length=0)
    axes[0].set_ylabel("Target policy at K4")
    handles = [
        Patch(color=color, label=label)
        for color, label in zip(
            palette,
            ["Inadmissible", "Retained after screening", "Certified dominated"],
            strict=True,
        )
    ]
    fig.legend(handles=handles, loc="lower center", ncol=3, frameon=False)
    fig.subplots_adjust(bottom=0.32, wspace=0.12)
    save(fig, directory, "mvp3_policy_admissibility")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    sns.set_theme(
        style="whitegrid",
        context="paper",
        rc={
            "font.family": "DejaVu Sans",
            "font.size": 9.5,
            "axes.labelcolor": INK,
            "text.color": INK,
            "axes.titlecolor": INK,
            "grid.color": "#e4eaee",
            "grid.linewidth": 0.6,
            "pdf.fonttype": 42,
            "axes.axisbelow": True,
        },
    )
    disposition(args.output)
    stock_paths(args.output)
    menu_plots(args.output)


if __name__ == "__main__":
    main()
