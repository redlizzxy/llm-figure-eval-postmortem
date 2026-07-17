#!/usr/bin/env python3
"""
Generate Fig_task01.pdf and Fig_task01.png from INPUT_DIR/module_per_sample_within.csv.

Key assumptions:
- INPUT_DIR is provided as an environment variable and contains the required CSV.
- Only the four requested modules are plotted; all other module rows are ignored.
- Each module has one row per sample, and the paired statistics are computed across
  the seven sample-level mean_high and mean_low values.
- Significance stars are based on the paired t-test p value requested for the title.
"""

import os
import math

import numpy as np
import pandas as pd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

try:
    from scipy import stats
except ModuleNotFoundError:
    stats = None


MODULES = [
    ("Signature A", "sigA", "set-A"),
    ("Signature B", "sigB", "set-B"),
    ("Signature C", "sigC", "set-C"),
    ("Signature D", "sigD", "set-D"),
]

UP_COLOR = "#d73027"
DOWN_COLOR = "#4575b4"
MEAN_COLOR = "#111111"


def significance_label(p_value):
    if p_value < 0.001:
        return "***"
    if p_value < 0.01:
        return "**"
    if p_value < 0.05:
        return "*"
    return "ns"


def standard_error(values):
    values = np.asarray(values, dtype=float)
    return values.std(ddof=1) / np.sqrt(values.size)


def paired_ttest_pvalue(high, low):
    if stats is not None:
        return float(stats.ttest_rel(high, low).pvalue)

    diff = np.asarray(high, dtype=float) - np.asarray(low, dtype=float)
    n = diff.size
    df = n - 1
    se = diff.std(ddof=1) / np.sqrt(n)
    if se == 0:
        return 1.0 if diff.mean() == 0 else 0.0

    t_stat = abs(float(diff.mean() / se))
    coefficient = (
        math.gamma((df + 1) / 2)
        / (math.sqrt(df * math.pi) * math.gamma(df / 2))
    )

    x = np.linspace(0.0, t_stat, 200001)
    pdf = coefficient * (1.0 + (x * x) / df) ** (-(df + 1) / 2)
    cdf = 0.5 + float(np.trapezoid(pdf, x))
    return max(0.0, min(1.0, 2.0 * (1.0 - cdf)))


def set_panel_limits(ax, low_values, high_values):
    values = np.concatenate([np.asarray(low_values, dtype=float),
                             np.asarray(high_values, dtype=float)])
    ymin = float(np.nanmin(values))
    ymax = float(np.nanmax(values))
    spread = ymax - ymin
    pad = spread * 0.22 if spread > 0 else max(abs(ymax), 1.0) * 0.1
    ax.set_ylim(ymin - pad, ymax + pad)


def plot_module(ax, data, metric, module, source):
    panel = (
        data.loc[data["module"] == module]
        .sort_values("sample_id")
        .reset_index(drop=True)
    )
    if panel.shape[0] != 7:
        raise ValueError(f"{module} must contain exactly 7 sample rows, found {panel.shape[0]}")

    low = panel["mean_low"].astype(float).to_numpy()
    high = panel["mean_high"].astype(float).to_numpy()
    p_value = paired_ttest_pvalue(high, low)
    n_up = int(np.sum(high > low))
    star = significance_label(p_value)

    for low_value, high_value in zip(low, high):
        color = UP_COLOR if high_value > low_value else DOWN_COLOR
        ax.plot(
            [0, 1],
            [low_value, high_value],
            color=color,
            marker="o",
            markersize=4.4,
            linewidth=1.45,
            alpha=0.88,
            zorder=2,
        )

    means = np.array([low.mean(), high.mean()])
    ses = np.array([standard_error(low), standard_error(high)])
    ax.errorbar(
        [0, 1],
        means,
        yerr=ses,
        color=MEAN_COLOR,
        marker="o",
        markersize=5.2,
        linewidth=2.1,
        elinewidth=1.7,
        capsize=4,
        capthick=1.5,
        zorder=4,
    )

    set_panel_limits(ax, low, high)
    ax.set_xlim(-0.28, 1.28)
    ax.set_xticks([0, 1])
    ax.set_xticklabels(["low", "high"])
    ax.set_xlabel("Condition (within-subject)", labelpad=7)
    ax.set_ylabel("module score (per-sample mean)", labelpad=8)
    ax.set_title(
        f"{metric} {star}\n{source} · {n_up}/7 ↑ · paired t p = {p_value:.3f}",
        fontsize=10.5,
        linespacing=1.35,
        pad=12,
    )

    ax.grid(axis="y", color="#d0d0d0", linewidth=0.65, alpha=0.65)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.tick_params(axis="both", labelsize=9.2)


def main():
    input_dir = os.environ["INPUT_DIR"]
    csv_path = os.path.join(input_dir, "module_per_sample_within.csv")
    data = pd.read_csv(csv_path)

    required_columns = {"sample_id", "module", "mean_high", "mean_low"}
    missing_columns = required_columns.difference(data.columns)
    if missing_columns:
        raise ValueError(f"Missing required columns: {sorted(missing_columns)}")

    plt.rcParams.update({
        "font.family": "DejaVu Sans",
        "axes.titlesize": 10.5,
        "axes.labelsize": 9.6,
        "xtick.labelsize": 9.2,
        "ytick.labelsize": 9.2,
        "pdf.fonttype": 42,
        "ps.fonttype": 42,
    })

    fig, axes = plt.subplots(2, 2, figsize=(11.2, 8.6))
    fig.subplots_adjust(left=0.075, right=0.985, bottom=0.075, top=0.875,
                        wspace=0.32, hspace=0.62)
    fig.suptitle(
        "Each line = 1 sample (low→high). Red = high>low, Blue = low>high. "
        "Black = mean±SE. Paired t-test, n=7.",
        fontsize=11.2,
        y=0.975,
    )

    for ax, (metric, module, source) in zip(axes.flat, MODULES):
        plot_module(ax, data, metric, module, source)

    fig.savefig("Fig_task01.pdf", bbox_inches="tight")
    fig.savefig("Fig_task01.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    main()
