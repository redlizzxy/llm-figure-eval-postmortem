#!/usr/bin/env python3
"""Create the four-panel per-sample paired module-score figure.

Key assumptions:
* The input CSV contains exactly seven samples for each requested module.  The
  script validates this rather than silently fabricating or dropping samples.
* ``mean_high`` and ``mean_low`` are already per-sample means, so the plotted
  paired t-test is performed across the seven sample-level values.
* A sample with an exactly equal high and low value is drawn in neutral gray;
  the requested red/blue semantics are otherwise applied strictly by ``>``
  and ``<``.
* The four panels use a uniform 2x2 layout and typography, while each panel's
  y-axis limits are independently determined from its own data and error bars.
"""

import os

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy.stats import ttest_rel


INPUT_DIR = os.environ["INPUT_DIR"]
INPUT_FILE = os.path.join(INPUT_DIR, "module_per_sample_within.csv")

MODULES = [
    ("Signature A", "sigA", "set-A"),
    ("Signature B", "sigB", "set-B"),
    ("Signature C", "sigC", "set-C"),
    ("Signature D", "sigD", "set-D"),
]

REQUIRED_COLUMNS = {
    "sample_id",
    "module",
    "n_high",
    "n_low",
    "mean_high",
    "mean_low",
    "diff",
    "wilcoxon_p",
    "direction",
}

RED = "#D73027"
BLUE = "#4575B4"
NEUTRAL = "#808080"
BLACK = "#111111"


def significance_stars(p_value):
    """Return the requested significance label for a p-value."""
    if p_value < 0.001:
        return "***"
    if p_value < 0.01:
        return "**"
    if p_value < 0.05:
        return "*"
    return "ns"


def format_p_value(p_value):
    """Format p-values as requested while retaining useful tiny-p information."""
    if p_value < 0.0005:
        return "<0.001"
    return f"{p_value:.3f}"


def load_and_validate():
    data = pd.read_csv(INPUT_FILE)
    missing = REQUIRED_COLUMNS.difference(data.columns)
    if missing:
        raise ValueError("Input CSV is missing columns: " + ", ".join(sorted(missing)))

    data = data[data["module"].isin([module for _, module, _ in MODULES])].copy()
    if data.empty:
        raise ValueError("None of the four requested modules were found in the input CSV.")

    value_columns = ["mean_high", "mean_low"]
    for column in value_columns:
        data[column] = pd.to_numeric(data[column], errors="raise")

    for _, module, _ in MODULES:
        subset = data[data["module"] == module]
        if len(subset) != 7:
            raise ValueError(
                f"Module {module!r} must have exactly 7 rows, found {len(subset)}."
            )
        if subset["sample_id"].nunique() != 7:
            raise ValueError(f"Module {module!r} must contain 7 unique sample_id values.")
        if subset[["mean_high", "mean_low"]].isna().any().any():
            raise ValueError(f"Module {module!r} contains missing mean values.")

    return data


def y_limits(low, high, mean_low, mean_high):
    """Choose a padded, independent y-range that includes all plotted elements."""
    se_low = np.std(low, ddof=1) / np.sqrt(len(low))
    se_high = np.std(high, ddof=1) / np.sqrt(len(high))
    plotted_min = min(np.min(low), np.min(high), mean_low - se_low, mean_high - se_high)
    plotted_max = max(np.max(low), np.max(high), mean_low + se_low, mean_high + se_high)
    span = plotted_max - plotted_min
    if span == 0:
        span = max(abs(plotted_max), 1.0)
    pad = 0.16 * span
    return plotted_min - pad, plotted_max + pad


def draw_panel(ax, data, title, module, gene_set):
    subset = data[data["module"] == module].copy()
    low = subset["mean_low"].to_numpy(dtype=float)
    high = subset["mean_high"].to_numpy(dtype=float)

    paired_test = ttest_rel(high, low, nan_policy="raise")
    p_value = float(paired_test.pvalue)
    n_up = int(np.sum(high > low))

    x = np.array([0.0, 1.0])
    for low_value, high_value in zip(low, high):
        if high_value > low_value:
            color = RED
        elif high_value < low_value:
            color = BLUE
        else:
            color = NEUTRAL
        ax.plot(
            x,
            [low_value, high_value],
            color=color,
            linewidth=1.5,
            alpha=0.78,
            marker="o",
            markersize=4.5,
            markerfacecolor=color,
            markeredgecolor="white",
            markeredgewidth=0.55,
            zorder=2,
        )

    means = np.array([np.mean(low), np.mean(high)])
    ses = np.array([
        np.std(low, ddof=1) / np.sqrt(len(low)),
        np.std(high, ddof=1) / np.sqrt(len(high)),
    ])
    ax.errorbar(
        x,
        means,
        yerr=ses,
        color=BLACK,
        linewidth=2.2,
        elinewidth=1.8,
        capsize=4,
        capthick=1.8,
        marker="o",
        markersize=6,
        markerfacecolor="white",
        markeredgecolor=BLACK,
        markeredgewidth=1.5,
        zorder=4,
    )

    ax.set_title(
        f"{title}  {significance_stars(p_value)}",
        fontsize=13,
        fontweight="bold",
        pad=26,
    )
    ax.text(
        0.5,
        1.035,
        f"{gene_set} · n_up/7 ↑ = {n_up}/7 · paired t p = {format_p_value(p_value)}",
        transform=ax.transAxes,
        ha="center",
        va="bottom",
        fontsize=8.5,
        color="#333333",
    )

    ax.set_xticks(x, ["low", "high"])
    ax.set_xlabel("Condition (within-subject)", fontsize=10)
    ax.set_ylabel("module score (per-sample mean)", fontsize=10)
    ax.set_xlim(-0.18, 1.18)
    ax.set_ylim(*y_limits(low, high, means[0], means[1]))
    ax.grid(axis="y", color="#D9D9D9", linewidth=0.8, alpha=0.8)
    ax.set_axisbelow(True)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color("#555555")
    ax.spines["bottom"].set_color("#555555")
    ax.tick_params(axis="both", labelsize=9, colors="#333333")


def main():
    data = load_and_validate()

    plt.rcParams.update({
        "font.family": "DejaVu Sans",
        "axes.titlelocation": "center",
        "pdf.fonttype": 42,
        "ps.fonttype": 42,
    })
    fig, axes = plt.subplots(2, 2, figsize=(12.5, 9.4), constrained_layout=False)
    axes = axes.ravel()
    fig.text(
        0.5,
        0.985,
        "Each line = 1 sample (low→high). Red = high>low, Blue = low>high. "
        "Black = mean±SE. Paired t-test, n=7.",
        ha="center",
        va="top",
        fontsize=10.5,
        color="#222222",
    )

    for ax, (title, module, gene_set) in zip(axes, MODULES):
        draw_panel(ax, data, title, module, gene_set)

    # Reserve a dedicated top band for the explanation and title/subtitle blocks.
    fig.subplots_adjust(left=0.09, right=0.985, bottom=0.09, top=0.88, wspace=0.32, hspace=0.48)
    fig.savefig("Fig_task01.pdf", bbox_inches="tight", facecolor="white")
    fig.savefig("Fig_task01.png", dpi=300, bbox_inches="tight", facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    main()
