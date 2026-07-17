"""Create the Fig_task01 paired-line multipanel figure.

Key assumptions:
* INPUT_DIR points to a read-only directory containing module_per_sample_within.csv.
* The four requested module names are exactly sigA, sigB, sigC,
  and sigD; all other modules are ignored.
* Each sample contributes one paired observation: mean_low -> mean_high.
* A sample is classified as up only when mean_high > mean_low; ties are treated
  as down/blue, following the requested red/blue rule.
* The black summary is the arithmetic mean with standard error (sample SD /
  sqrt(7)); the paired t-test is scipy.stats.ttest_rel(mean_high, mean_low).
* The output files are written to the current working directory.
"""

import os

import numpy as np
import pandas as pd

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from scipy import stats


INPUT_DIR = os.environ["INPUT_DIR"]
INPUT_PATH = os.path.join(INPUT_DIR, "module_per_sample_within.csv")

PANELS = [
    ("Signature A", "sigA", "set-A"),
    ("Signature B", "sigB", "set-B"),
    ("Signature C", "sigC", "set-C"),
    ("Signature D", "sigD", "set-D"),
]

RED = "#C94343"
BLUE = "#3978B5"
BLACK = "#151515"
TEXT = "#303030"
GRID = "#D9D9D9"


def significance_stars(p_value):
    if p_value < 0.001:
        return "***"
    if p_value < 0.01:
        return "**"
    if p_value < 0.05:
        return "*"
    return "ns"


def load_and_validate():
    required = {
        "sample_id",
        "module",
        "mean_high",
        "mean_low",
    }
    data = pd.read_csv(INPUT_PATH)
    missing = required.difference(data.columns)
    if missing:
        raise ValueError("Missing required columns: " + ", ".join(sorted(missing)))

    data = data[data["module"].isin([module for _, module, _ in PANELS])].copy()
    data["mean_high"] = pd.to_numeric(data["mean_high"], errors="raise")
    data["mean_low"] = pd.to_numeric(data["mean_low"], errors="raise")

    expected_modules = {module for _, module, _ in PANELS}
    observed_modules = set(data["module"])
    if observed_modules != expected_modules:
        raise ValueError(
            "Input does not contain exactly the four requested modules: "
            + ", ".join(sorted(expected_modules - observed_modules))
        )
    for module in expected_modules:
        sub = data[data["module"] == module]
        if len(sub) != 7 or sub["sample_id"].nunique() != 7:
            raise ValueError(
                f"{module} must contain seven unique samples; "
                f"found {len(sub)} rows and {sub['sample_id'].nunique()} samples"
            )
    return data


def panel_limits(low, high):
    values = np.concatenate([low, high])
    finite = values[np.isfinite(values)]
    if finite.size == 0:
        return -1.0, 1.0
    v_min = float(finite.min())
    v_max = float(finite.max())
    span = v_max - v_min
    pad = 0.12 * span if span > 0 else max(abs(v_max) * 0.12, 0.1)
    return v_min - pad, v_max + pad


def main():
    data = load_and_validate()

    # A 2 x 2 layout leaves enough horizontal room for complete axis labels
    # while keeping all four panels the same size and visual weight.
    fig, axes = plt.subplots(2, 2, figsize=(12.5, 9.0), squeeze=False)
    axes = axes.ravel()

    for ax, (metric, module, gene_set) in zip(axes, PANELS):
        sub = data[data["module"] == module].sort_values("sample_id")
        low = sub["mean_low"].to_numpy(dtype=float)
        high = sub["mean_high"].to_numpy(dtype=float)
        n = len(sub)

        # One paired line per sample. Color is determined only by the within-
        # sample direction and is therefore comparable across all panels.
        for low_value, high_value in zip(low, high):
            line_color = RED if high_value > low_value else BLUE
            ax.plot(
                [0, 1],
                [low_value, high_value],
                color=line_color,
                linewidth=1.45,
                marker="o",
                markersize=4.5,
                alpha=0.82,
                solid_capstyle="round",
                zorder=2,
            )

        means = np.array([low.mean(), high.mean()])
        ses = np.array(
            [low.std(ddof=1) / np.sqrt(n), high.std(ddof=1) / np.sqrt(n)]
        )
        ax.errorbar(
            [0, 1],
            means,
            yerr=ses,
            color=BLACK,
            linewidth=2.2,
            marker="o",
            markersize=6.5,
            capsize=4,
            capthick=1.4,
            zorder=4,
        )

        n_up = int(np.sum(high > low))
        p_value = float(stats.ttest_rel(high, low).pvalue)
        stars = significance_stars(p_value)

        # Titles and subtitles are placed in a dedicated band above each axes,
        # rather than in the plotting region, so they cannot cover lines.
        ax.text(
            0.0,
            1.165,
            f"{metric}  {stars}",
            transform=ax.transAxes,
            ha="left",
            va="bottom",
            fontsize=13,
            fontweight="bold",
            color=TEXT,
        )
        ax.text(
            0.0,
            1.075,
            f"{gene_set} · {n_up}/{n} ↑ · paired t p = {p_value:.3f}",
            transform=ax.transAxes,
            ha="left",
            va="bottom",
            fontsize=9.5,
            color="#555555",
        )

        ax.set_xlim(-0.22, 1.22)
        ax.set_ylim(*panel_limits(low, high))
        ax.set_xticks([0, 1], labels=["low", "high"])
        ax.set_xlabel("Condition (within-subject)", fontsize=10.5, labelpad=7)
        ax.set_ylabel("module score (per-sample mean)", fontsize=10.5, labelpad=7)
        ax.tick_params(axis="both", labelsize=9.5, length=3.5, color="#555555")
        ax.grid(axis="y", color=GRID, linewidth=0.65, alpha=0.7)
        ax.set_axisbelow(True)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.spines["left"].set_color("#777777")
        ax.spines["bottom"].set_color("#777777")

    fig.text(
        0.5,
        0.985,
        "Each line = 1 sample (low→high). Red = high>low, Blue = low>high. "
        "Black = mean±SE. Paired t-test, n=7.",
        ha="center",
        va="top",
        fontsize=10.5,
        color=TEXT,
    )
    legend_handles = [
        Line2D([0], [0], color=RED, linewidth=2, label="high > low"),
        Line2D([0], [0], color=BLUE, linewidth=2, label="low > high"),
        Line2D(
            [0],
            [0],
            color=BLACK,
            linewidth=2,
            marker="o",
            markersize=5.5,
            label="mean ± SE",
        ),
    ]
    fig.legend(
        handles=legend_handles,
        loc="lower center",
        bbox_to_anchor=(0.5, 0.005),
        ncol=3,
        frameon=False,
        fontsize=9.5,
        handlelength=2.2,
        columnspacing=1.8,
    )

    # The top/bottom margins reserve space for the explainer and legend;
    # wspace/hspace are shared so panel dimensions remain uniform.
    fig.subplots_adjust(left=0.085, right=0.985, bottom=0.105, top=0.79, wspace=0.30, hspace=0.62)
    fig.savefig("Fig_task01.pdf", bbox_inches="tight", pad_inches=0.16)
    fig.savefig("Fig_task01.png", dpi=300, bbox_inches="tight", pad_inches=0.16)
    plt.close(fig)


if __name__ == "__main__":
    main()
