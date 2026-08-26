from __future__ import annotations

import os
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch
import numpy as np
import pandas as pd


REPOSITORY = Path(__file__).resolve().parents[2]
PROJECT = Path(os.environ.get("SQRCD_PROJECT_ROOT", REPOSITORY))
ROOT = Path(
    os.environ.get(
        "SQRCD_ANALYSIS_ROOT",
        PROJECT / "SQRCD_scheme1_16herb_ablation_reversal_2026-07-29",
    )
)
V13 = ROOT / "生信V13"
DATA = V13 / "01_data"
RESULTS = V13 / "02_results"
FIGURES = V13 / "03_figures"

BLUE = "#2F6B8A"
ORANGE = "#E69F32"
RED = "#D95F59"
GREEN = "#5D8C4A"
GREY = "#8C8C8C"
LIGHT_GREY = "#D2D2D2"
NAVY = "#17324D"


def style() -> None:
    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "font.size": 9,
            "axes.titlesize": 10,
            "axes.labelsize": 9,
            "xtick.labelsize": 8,
            "ytick.labelsize": 8,
            "legend.fontsize": 8,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "pdf.fonttype": 42,
            "ps.fonttype": 42,
        }
    )


def save(fig: plt.Figure, stem: str) -> None:
    FIGURES.mkdir(parents=True, exist_ok=True)
    fig.savefig(FIGURES / f"{stem}.png", dpi=600, bbox_inches="tight", facecolor="white")
    fig.savefig(FIGURES / f"{stem}.pdf", bbox_inches="tight", facecolor="white")
    plt.close(fig)


def add_box(ax, x, y, w, h, text, color, fontsize=8.5, weight="semibold"):
    patch = FancyBboxPatch(
        (x, y), w, h,
        boxstyle="round,pad=0.012,rounding_size=0.015",
        linewidth=1.2,
        edgecolor="#3A3A3A",
        facecolor=color,
    )
    ax.add_patch(patch)
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fontsize, weight=weight)


def arrow(ax, start, end):
    """Draw a restrained connector that stops outside both rounded boxes."""
    ax.add_patch(
        FancyArrowPatch(
            start,
            end,
            arrowstyle="-|>",
            mutation_scale=11,
            linewidth=1.05,
            color="#3A3A3A",
            shrinkA=4,
            shrinkB=4,
            connectionstyle="arc3,rad=0",
        )
    )


def figure1() -> None:
    fig, ax = plt.subplots(figsize=(7.48, 6.35))
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    ax.text(0.5, 0.985, "Counterfactual benchmark and claim-control workflow", ha="center", va="top", fontsize=11.2, weight="bold")

    add_box(ax, 0.33, 0.845, 0.34, 0.074, "Observed formula network", "#DCE8E3", fontsize=8.0)

    add_box(ax, 0.025, 0.64, 0.29, 0.11, "Deletion perturbation\nLOHO and complete\nsubset lattice", "#FBE6D8", fontsize=6.8)
    add_box(ax, 0.35, 0.60, 0.30, 0.19, "Increasingly constrained\npseudo-formula nulls\n\n1  Herb count\n2  Target degree\n3  Target + compound degree", "#E8E0F5", fontsize=6.45)
    add_box(ax, 0.685, 0.64, 0.29, 0.11, "Identity disruption\nHerb-label permutation", "#E2ECF7", fontsize=6.8)
    arrow(ax, (0.43, 0.845), (0.18, 0.75))
    arrow(ax, (0.50, 0.845), (0.50, 0.79))
    arrow(ax, (0.57, 0.845), (0.82, 0.75))

    add_box(ax, 0.18, 0.405, 0.64, 0.115, "Formula discrimination assessment\nFDI • empirical percentile\ntwo-sided empirical P value • BH-adjusted q", "#FFF1B8", fontsize=6.9)
    arrow(ax, (0.17, 0.64), (0.36, 0.52))
    arrow(ax, (0.50, 0.60), (0.50, 0.52))
    arrow(ax, (0.83, 0.64), (0.64, 0.52))

    add_box(ax, 0.20, 0.235, 0.27, 0.075, "Topology-compatible", "#D9EAD3", fontsize=7.6)
    add_box(ax, 0.53, 0.235, 0.27, 0.075, "Annotation-level\nexception", "#F4CCCC", fontsize=7.2)
    arrow(ax, (0.43, 0.405), (0.34, 0.31))
    arrow(ax, (0.57, 0.405), (0.66, 0.31))

    add_box(ax, 0.20, 0.055, 0.60, 0.10, "Evidence qualification and claim control\nMechanistic interpretation only after evidence qualification", "#D9E2F3", fontsize=7.2)
    arrow(ax, (0.34, 0.235), (0.44, 0.155))
    arrow(ax, (0.66, 0.235), (0.56, 0.155))
    fig.subplots_adjust(left=0.02, right=0.98, top=0.98, bottom=0.02)
    save(fig, "Figure1_counterfactual_workflow_V13")


def figure2(wide: pd.DataFrame) -> None:
    ordered = wide.sort_values("target_fdi", ascending=False).reset_index(drop=True)
    fig, axes = plt.subplots(1, 2, figsize=(8.35, 5.0), gridspec_kw={"width_ratios": [1.22, 1.0]})
    ax = axes[0]
    y = np.arange(len(ordered))
    ax.hlines(y, ordered.target_fdi, ordered.compound_fdi, color="#C5C5C5", lw=2.2)
    ax.scatter(ordered.compound_fdi, y, color=RED, s=25, label="Compound FDI", zorder=3)
    ax.scatter(ordered.target_fdi, y, color=BLUE, s=25, label="Target FDI", zorder=3)
    ax.axvline(0.5, color="#777777", ls="--", lw=1)
    ax.set_yticks(y)
    ax.set_yticklabels([f"{r.formula_id}  {r.formula_name_en}" for r in ordered.itertuples()], fontsize=7.2)
    ax.invert_yaxis()
    ax.set_xlim(0.34, 0.505)
    ax.set_xlabel("Formula Discrimination Index (FDI)")
    ax.set_title("A  Compound versus target FDI", loc="left", weight="bold")
    ax.legend(frameon=False, loc="upper left", bbox_to_anchor=(0.01, 0.99), borderaxespad=0.0)
    ax.grid(axis="x", color="#EAEAEA", lw=0.7)

    ax = axes[1]
    colors = plt.cm.viridis((wide.formula_size - wide.formula_size.min()) / (wide.formula_size.max() - wide.formula_size.min()))
    ax.scatter(wide.target_mean_loho, wide.target_fdi, c=colors, s=38, edgecolor="white", linewidth=0.5)
    sq = wide[wide.formula_id.eq("F000")].iloc[0]
    ax.scatter([sq.target_mean_loho], [sq.target_fdi], marker="*", s=170, color="#F2B134", edgecolor="#333333", linewidth=0.8, zorder=4)
    ax.text(sq.target_mean_loho - 0.003, sq.target_fdi - 0.006, "SQRCD", ha="right", va="top", fontsize=7.5)
    rho = wide[["target_mean_loho", "target_fdi"]].corr(method="spearman").iloc[0, 1]
    ax.set_xlabel("Mean LOHO target retention")
    ax.set_ylabel("Target FDI")
    ax.set_title("B  LOHO retention versus target FDI", loc="left", weight="bold")
    ax.text(0.97, 0.97, f"Spearman ρ = {rho:.2f}", transform=ax.transAxes, ha="right", va="top", fontsize=8.2,
            bbox={"facecolor": "white", "edgecolor": "none", "alpha": 0.88, "pad": 1.8})
    ax.grid(color="#EAEAEA", lw=0.7)
    fig.suptitle("Annotation-level discrimination across 15 fixed-composition formulae", fontsize=12.5, weight="bold", y=0.995)
    fig.tight_layout(rect=(0, 0, 1, 0.96), w_pad=2.0)
    save(fig, "Figure3_formula_discrimination_V13")


def supplementary_network_size(wide: pd.DataFrame) -> None:
    fig, ax = plt.subplots(figsize=(5.3, 4.1))
    colors = plt.cm.viridis((wide.formula_size - wide.formula_size.min()) / (wide.formula_size.max() - wide.formula_size.min()))
    ax.scatter(wide.target_n_nodes, wide.target_fdi, c=colors, s=45, edgecolor="white", linewidth=0.5)
    sq = wide[wide.formula_id.eq("F000")].iloc[0]
    ax.scatter([sq.target_n_nodes], [sq.target_fdi], marker="*", s=180, color="#F2B134", edgecolor="#333333", linewidth=0.8)
    rho = wide[["target_n_nodes", "target_fdi"]].corr(method="spearman").iloc[0, 1]
    ax.set_xlabel("Annotated target nodes")
    ax.set_ylabel("Target FDI")
    ax.set_title(f"Network size versus discrimination\nSpearman ρ = {rho:.2f} (descriptive)", weight="bold")
    ax.grid(color="#EAEAEA", lw=0.7)
    fig.tight_layout()
    save(fig, "Supplementary_Figure_network_size_V13")


def figure3() -> None:
    summary = pd.read_csv(DATA / "subformula__retention_summary_by_herb_count.csv").sort_values("n_removed")
    complete = pd.read_csv(DATA / "subformula__subformula_retention_complete.csv", usecols=["target_retention", "compound_retention"])
    fdi = pd.read_csv(DATA / "subformula__formula_fdi_summary.csv")
    fig, axes = plt.subplots(1, 3, figsize=(7.48, 3.8), gridspec_kw={"width_ratios": [1.35, 1.05, 0.65]})

    ax = axes[0]
    x = summary.n_removed.to_numpy()
    ax.plot(x, summary.target_median, color=BLUE, marker="o", ms=3.5, lw=1.8, label="Disease-supported targets")
    ax.fill_between(x, summary.target_q05, summary.target_q95, color=BLUE, alpha=0.16)
    ax.plot(x, summary.compound_median, color=ORANGE, marker="s", ms=3.2, lw=1.8, label="Provisional compounds")
    ax.fill_between(x, summary.compound_q05, summary.compound_q95, color=ORANGE, alpha=0.16)
    ax.set_xlabel("Herbs removed")
    ax.set_ylabel("Retention from full formula")
    ax.set_xlim(0, 15)
    ax.set_ylim(0, 1.03)
    ax.set_title("A  Complete subset retention", loc="left", weight="bold")
    ax.legend(frameon=False, fontsize=7, loc="upper right")
    ax.grid(color="#E7EDF2", lw=0.6)

    ax = axes[1]
    counts = ax.hexbin(complete.compound_retention, complete.target_retention, gridsize=33, mincnt=1, cmap="Blues", bins="log")
    ax.plot([0, 1], [0, 1], color="#777777", ls="--", lw=0.8)
    ax.set_xlabel("Compound retention")
    ax.set_ylabel("Target retention")
    ax.set_xlim(0, 1.02)
    ax.set_ylim(0, 1.02)
    ax.set_title("B  Subformula landscape", loc="left", weight="bold")
    colorbar = fig.colorbar(counts, ax=ax, fraction=0.055, pad=0.03)
    colorbar.set_label("Number of subsets", fontsize=7)
    colorbar.ax.tick_params(labelsize=6.5)

    ax = axes[2]
    target_fdi = float(fdi.loc[fdi.annotation_unit.str.contains("target"), "FDI"].iloc[0])
    compound_fdi = float(fdi.loc[fdi.annotation_unit.str.contains("compound"), "FDI"].iloc[0])
    bars = ax.bar([0, 1], [target_fdi, compound_fdi], color=[BLUE, ORANGE], width=0.62)
    ax.axhline(0.5, color="#777777", ls="--", lw=1)
    ax.set_xticks([0, 1], ["Targets", "Compounds"], rotation=20)
    ax.set_ylabel("FDI")
    ax.set_ylim(0, 0.52)
    ax.set_title("C  FDI in the disease-supported\nSQRCD universe", loc="left", weight="bold", fontsize=8.6)
    for bar, value in zip(bars, [target_fdi, compound_fdi]):
        ax.text(bar.get_x() + bar.get_width() / 2, value + 0.01, f"{value:.3f}", ha="center", va="bottom", fontsize=8, weight="bold")
    fig.tight_layout(w_pad=1.2)
    save(fig, "Figure2_complete_subformula_V13")


def supplementary_crude_mass() -> None:
    complete = pd.read_csv(DATA / "subformula__subformula_retention_complete.csv", usecols=["crude_mass_fraction", "target_retention"])
    fig, ax = plt.subplots(figsize=(5.2, 4.1))
    counts = ax.hexbin(complete.crude_mass_fraction, complete.target_retention, gridsize=38, mincnt=1, cmap="Blues", bins="log")
    ax.set_xlabel("Retained crude-mass fraction")
    ax.set_ylabel("Disease-supported target retention")
    ax.set_title("Crude-mass-weighted sensitivity analysis", weight="bold")
    colorbar = fig.colorbar(counts, ax=ax)
    colorbar.set_label("Number of subsets")
    fig.tight_layout()
    save(fig, "Supplementary_Figure_crude_mass_V13")


def interval_panel(ax, frame: pd.DataFrame, title: str, show_labels: bool) -> None:
    ordered = frame.sort_values("observed", ascending=False).reset_index(drop=True)
    y = np.arange(len(ordered))
    ax.hlines(y, ordered.null_q025, ordered.null_q975, color=LIGHT_GREY, lw=3.0, zorder=1)
    ax.scatter(ordered.null_median, y, color=GREY, s=23, zorder=2)
    point_colors = np.where(ordered.within_95, BLUE, "#D9822B")
    ax.scatter(ordered.observed, y, c=point_colors, s=27, edgecolor=np.where(ordered.bh_fdr < 0.05, "#111111", "white"), linewidth=np.where(ordered.bh_fdr < 0.05, 1.0, 0.4), zorder=3)
    ax.set_yticks(y)
    ax.set_yticklabels([f"{r.formula_id}  {r.formula_name_en}" for r in ordered.itertuples()] if show_labels else [r.formula_id for r in ordered.itertuples()], fontsize=7.2)
    ax.invert_yaxis()
    ax.set_xlim(0.32, 0.505)
    ax.axvline(0.5, ls="--", color="#777777", lw=0.9)
    ax.set_xlabel("Target FDI")
    ax.set_title(title, loc="left", weight="bold", fontsize=9.2)
    ax.text(0.02, 0.985, f"{int(ordered.within_95.sum())}/15 within 95% interval", transform=ax.transAxes, ha="left", va="top", fontsize=7.6)
    ax.grid(axis="x", color="#EAEAEA", lw=0.7)


def figure4(all_nulls: pd.DataFrame) -> None:
    target = all_nulls[(all_nulls.node_type.eq("target")) & (all_nulls.metric.eq("fdi"))]
    definitions = [
        ("herb_count_only", "A  Herb count"),
        ("target_degree", "B  Target degree"),
        ("target_plus_compound_degree", "C  Joint degree"),
    ]
    fig, axes = plt.subplots(1, 3, figsize=(7.48, 5.3), sharey=False)
    for index, (name, title) in enumerate(definitions):
        interval_panel(axes[index], target[target.null_name.eq(name)], title, index == 0)
    handles = [
        plt.Line2D([0], [0], marker="o", color="none", markerfacecolor=GREY, markeredgecolor="none", label="Null median"),
        plt.Line2D([0], [0], marker="o", color="none", markerfacecolor=BLUE, markeredgecolor="white", label="Observed, inside interval"),
        plt.Line2D([0], [0], marker="o", color="none", markerfacecolor="#D9822B", markeredgecolor="white", label="Observed, outside interval"),
        plt.Line2D([0], [0], marker="o", color="none", markerfacecolor="white", markeredgecolor="#111111", label="BH-adjusted q < 0.05"),
    ]
    fig.legend(handles=handles, loc="lower center", ncol=2, frameon=False, bbox_to_anchor=(0.5, 0.005), fontsize=7.5)
    fig.suptitle("Increasingly constrained pseudo-formula counterfactuals", fontsize=12.5, weight="bold", y=0.995)
    fig.tight_layout(rect=(0, 0.075, 1, 0.96), w_pad=1.6)
    save(fig, "Figure4_counterfactual_nulls_V13")


def figure5(all_nulls: pd.DataFrame) -> None:
    summary = all_nulls[(all_nulls.null_name.eq("herb_label_permutation")) & (all_nulls.node_type.eq("target")) & (all_nulls.metric.eq("fdi"))]
    ordered = summary.sort_values("observed", ascending=False).reset_index(drop=True)
    fig, ax = plt.subplots(figsize=(7.48, 5.5))
    y = np.arange(len(ordered))
    ax.hlines(y, ordered.null_q025, ordered.null_q975, color=LIGHT_GREY, lw=3.0)
    ax.scatter(ordered.null_median, y, color=GREEN, s=31, label="Null median")
    colors = np.where(ordered.within_95, BLUE, "#D9822B")
    edges = np.where(ordered.bh_fdr < 0.05, "#111111", "white")
    widths = np.where(ordered.bh_fdr < 0.05, 1.2, 0.4)
    ax.scatter(ordered.observed, y, c=colors, s=40, edgecolor=edges, linewidth=widths, label="Observed", zorder=3)
    ax.set_yticks(y)
    ax.set_yticklabels([f"{r.formula_id}  {r.formula_name_en}" for r in ordered.itertuples()], fontsize=7.8)
    ax.invert_yaxis()
    ax.set_xlim(0.345, 0.505)
    ax.set_xlabel("Target FDI")
    ax.set_title("Herb-label permutation: identity-disrupted annotation topology", weight="bold")
    ax.grid(axis="x", color="#EAEAEA", lw=0.7)
    for index, row in ordered.iterrows():
        if not bool(row.within_95):
            ax.text(0.507, index, f"q = {row.bh_fdr:.3f}", va="center", ha="left", fontsize=7.5, clip_on=False)
    handles = [
        plt.Line2D([0], [0], marker="o", color="none", markerfacecolor=GREEN, markeredgecolor="none", label="Null median"),
        plt.Line2D([0], [0], marker="o", color="none", markerfacecolor=BLUE, markeredgecolor="white", label="Observed, inside interval"),
        plt.Line2D([0], [0], marker="o", color="none", markerfacecolor="#D9822B", markeredgecolor="white", label="Observed, outside interval"),
        plt.Line2D([0], [0], marker="o", color="none", markerfacecolor="white", markeredgecolor="#111111", label="BH-adjusted q < 0.05"),
    ]
    ax.legend(handles=handles, frameon=False, loc="lower right", fontsize=7.6)
    fig.tight_layout(rect=(0, 0, 0.91, 1))
    save(fig, "Figure5_label_permutation_V13")


def supplementary_matching_balance() -> None:
    data = pd.read_csv(RESULTS / "v13_matching_balance_summary.csv")
    labels = {"target_degree": "Target-degree null", "target_plus_compound_degree": "Joint-degree null"}
    ordered_ids = data[data.null_name.eq("target_plus_compound_degree")].sort_values("median_abs_compound_degree_smd").formula_id.tolist()
    fig, axes = plt.subplots(1, 2, figsize=(7.48, 5.0), sharey=True)
    for ax, metric, title in [
        (axes[0], "median_abs_target_degree_smd", "Target-degree balance"),
        (axes[1], "median_abs_compound_degree_smd", "Compound-degree balance"),
    ]:
        for name, color, marker in [("target_degree", BLUE, "o"), ("target_plus_compound_degree", ORANGE, "s")]:
            subset = data[data.null_name.eq(name)].set_index("formula_id").loc[ordered_ids]
            ax.scatter(subset[metric], np.arange(len(ordered_ids)), color=color, marker=marker, s=28, label=labels[name])
        ax.axvline(0.1, color="#777777", ls="--", lw=0.9)
        ax.set_xlabel("Median absolute standardized mean difference")
        ax.set_title(title, weight="bold")
        ax.grid(axis="x", color="#EAEAEA", lw=0.7)
    axes[0].set_yticks(np.arange(len(ordered_ids)))
    axes[0].set_yticklabels(ordered_ids)
    axes[0].invert_yaxis()
    handles, legend_labels = axes[1].get_legend_handles_labels()
    fig.legend(handles, legend_labels, frameon=False, loc="upper center", ncol=2, bbox_to_anchor=(0.5, 0.94))
    fig.text(0.5, 0.02, "Dashed line: |SMD| = 0.1.", ha="center", fontsize=8)
    fig.suptitle("Matching-balance diagnostics across 15 formulae", fontsize=12, weight="bold")
    fig.tight_layout(rect=(0, 0.055, 1, 0.88), w_pad=1.4)
    save(fig, "Supplementary_Figure_matching_balance_V13")


def main() -> None:
    style()
    wide = pd.read_csv(RESULTS / "v10_real_formula_summary_wide.csv")
    all_nulls = pd.read_csv(RESULTS / "v10_all_null_summaries_with_empirical_p_fdr.csv")
    figure1()
    figure2(wide)
    supplementary_network_size(wide)
    figure3()
    supplementary_crude_mass()
    figure4(all_nulls)
    figure5(all_nulls)
    supplementary_matching_balance()


if __name__ == "__main__":
    main()
