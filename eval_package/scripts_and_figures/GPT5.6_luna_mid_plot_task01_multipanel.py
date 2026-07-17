"""Create the four-panel per-sample paired-line figure requested in PROMPT.md.

Key assumptions:
* INPUT_DIR is provided in the environment and contains the read-only input CSV.
* The four requested modules have exactly seven samples each; rows are paired by
  sample within each module, and the CSV order is not used for pairing.
* Direction is determined only from mean_high > mean_low (red) or mean_high <
  mean_low (blue); the direction and wilcoxon_p columns are not used for plotting
  or inference.
* Error bars are standard errors of the seven per-sample means, and the reported
  p-value is a two-sided paired t-test over those seven pairs.
"""

import os

import numpy as np
import pandas as pd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy import stats


INPUT_DIR = os.environ["INPUT_DIR"]
INPUT_FILE = os.path.join(INPUT_DIR, "module_per_sample_within.csv")

PANELS = [
    ("Signature A", "sigA", "set-A"),
    ("Signature B", "sigB", "set-B"),
    ("Signature C", "sigC", "set-C"),
    ("Signature D", "sigD", "set-D"),
]

RED = "#C44E52"
BLUE = "#4C78A8"
BLACK = "#111111"
GREY = "#555555"


def significance_stars(p_value):
    if p_value < 0.001:
        return "***"
    if p_value < 0.01:
        return "**"
    if p_value < 0.05:
        return "*"
    return "ns"


def main():
    df = pd.read_csv(INPUT_FILE)
    required = {"sample_id", "module", "mean_high", "mean_low"}
    missing = required.difference(df.columns)
    if missing:
        raise ValueError(f"Input CSV is missing required columns: {sorted(missing)}")

    fig, axes = plt.subplots(1, 4, figsize=(18, 5.8), sharey=False)

    for ax, (metric, module, gene_set) in zip(axes, PANELS):
        sub = df.loc[df["module"].eq(module), ["sample_id", "mean_high", "mean_low"]].copy()
        sub = sub.sort_values("sample_id")
        if len(sub) != 7 or sub["sample_id"].nunique() != 7:
            raise ValueError(f"{module} must contain seven unique samples")
        if sub[["mean_high", "mean_low"]].isna().any().any():
            raise ValueError(f"{module} contains missing mean values")

        low = sub["mean_low"].to_numpy(dtype=float)
        high = sub["mean_high"].to_numpy(dtype=float)
        n = len(sub)

        # One paired line per sample; equality is rendered blue by convention.
        for low_value, high_value in zip(low, high):
            color = RED if high_value > low_value else BLUE
            ax.plot(
                [0, 1],
                [low_value, high_value],
                color=color,
                linewidth=1.4,
                marker="o",
                markersize=4.5,
                alpha=0.88,
                zorder=2,
            )

        means = np.array([low.mean(), high.mean()])
        ses = np.array([
            low.std(ddof=1) / np.sqrt(n),
            high.std(ddof=1) / np.sqrt(n),
        ])
        ax.errorbar(
            [0, 1],
            means,
            yerr=ses,
            color=BLACK,
            linewidth=2.4,
            marker="o",
            markersize=7,
            capsize=4,
            capthick=1.4,
            zorder=4,
        )

        p_value = float(stats.ttest_rel(high, low).pvalue)
        n_up = int(np.sum(high > low))
        stars = significance_stars(p_value)

        # Keep all statistics above the axes, separated from the data region.
        ax.set_title(f"{metric}  {stars}", fontsize=13, fontweight="bold", pad=28)
        ax.text(
            0.5,
            1.025,
            f"{gene_set} · {n_up}/7 ↑ · paired t p = {p_value:.3f}",
            transform=ax.transAxes,
            ha="center",
            va="bottom",
            fontsize=8.8,
            color=GREY,
            clip_on=False,
        )

        # Independent y-axis scaling, with room for both sample traces and SE bars.
        y_values = np.concatenate([low, high, means - ses, means + ses])
        y_min, y_max = float(y_values.min()), float(y_values.max())
        span = y_max - y_min
        pad = max(span * 0.13, abs(y_min) * 0.04, abs(y_max) * 0.04, 1e-3)
        ax.set_ylim(y_min - pad, y_max + pad)
        ax.set_xlim(-0.28, 1.28)
        ax.set_xticks([0, 1], labels=["low", "high"])
        ax.set_xlabel("Condition (within-subject)", fontsize=10)
        ax.set_ylabel("module score (per-sample mean)", fontsize=10)
        ax.tick_params(axis="both", labelsize=9)
        ax.grid(axis="y", color="#D9D9D9", linewidth=0.7, alpha=0.65)
        ax.set_axisbelow(True)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)

    fig.text(
        0.5,
        0.985,
        "Each line = 1 sample (low→high). Red = high>low, Blue = low>high. Black = mean±SE. Paired t-test, n=7.",
        ha="center",
        va="top",
        fontsize=10,
        color=GREY,
    )
    fig.subplots_adjust(left=0.055, right=0.995, bottom=0.18, top=0.77, wspace=0.42)
    fig.savefig("Fig_task01.pdf", bbox_inches="tight")
    fig.savefig("Fig_task01.png", dpi=300, bbox_inches="tight")
    plt.close(fig)
    print("Wrote Fig_task01.pdf and Fig_task01.png")


if __name__ == "__main__":
    main()
