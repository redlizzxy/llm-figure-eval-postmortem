#!/usr/bin/env python3
"""Create the four-panel within-sample condition module-score figure.

Key assumptions:
* INPUT_DIR contains exactly one row per sample and requested module; duplicate
  sample/module rows are treated as an input error rather than silently pooled.
* A two-sided paired t-test is used, as requested.  NaN pairs are excluded only
  for the affected module, and each panel reports the resulting paired n.
* Red and blue encode the sign of the observed within-sample difference only;
  their use is identical in every panel.
"""

import os

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy.stats import ttest_rel


INPUT_DIR = os.environ["INPUT_DIR"]
INPUT_FILE = os.path.join(INPUT_DIR, "module_per_sample_within.csv")
OUTPUT_PDF = "Fig_task01.pdf"
OUTPUT_PNG = "Fig_task01.png"

PANELS = [
    ("Signature A", "sigA", "set-A"),
    ("Signature B", "sigB", "set-B"),
    ("Signature C", "sigC", "set-C"),
    ("Signature D", "sigD", "set-D"),
]
REQUIRED_COLUMNS = {"sample_id", "module", "mean_high", "mean_low"}

UP_COLOR = "#C73E3A"
DOWN_COLOR = "#2878B5"
MEAN_COLOR = "#111111"


def significance(p_value):
    """Return the requested significance code."""
    if not np.isfinite(p_value):
        return "ns"
    if p_value < 0.001:
        return "***"
    if p_value < 0.01:
        return "**"
    if p_value < 0.05:
        return "*"
    return "ns"


def format_p(p_value):
    """Format p consistently while retaining very small values."""
    if not np.isfinite(p_value):
        return "NA"
    if p_value < 0.001:
        return "<0.001"
    return f"{p_value:.3f}"


def padded_limits(values):
    """Return independent, readable y limits for one panel."""
    lo, hi = np.min(values), np.max(values)
    spread = hi - lo
    pad = max(0.08 * spread, 0.02 * max(abs(lo), abs(hi), 0.01))
    return lo - pad, hi + pad


def main():
    data = pd.read_csv(INPUT_FILE)
    missing = REQUIRED_COLUMNS.difference(data.columns)
    if missing:
        raise ValueError(f"Missing required columns: {sorted(missing)}")

    plt.rcParams.update({
        "font.family": "DejaVu Sans",
        "font.size": 9,
        "axes.labelsize": 9,
        "axes.titlesize": 11,
        "xtick.labelsize": 9,
        "ytick.labelsize": 8,
        "pdf.fonttype": 42,
        "ps.fonttype": 42,
    })

    fig, axes = plt.subplots(2, 2, figsize=(10.6, 8.4))
    axes = axes.ravel()
    fig.text(
        0.5, 0.974,
        "Each line = 1 sample (low→high). Red = high>low, Blue = low>high. "
        "Black = mean±SE. Paired t-test, n=7.",
        ha="center", va="top", fontsize=10,
    )

    for ax, (metric, module, source) in zip(axes, PANELS):
        panel = data.loc[data["module"] == module,
                         ["sample_id", "mean_low", "mean_high"]].copy()
        if panel.empty:
            raise ValueError(f"No rows found for module {module!r}")
        if panel["sample_id"].duplicated().any():
            raise ValueError(f"Duplicate sample rows found for module {module!r}")

        panel[["mean_low", "mean_high"]] = panel[["mean_low", "mean_high"]].apply(
            pd.to_numeric, errors="coerce"
        )
        panel = panel.dropna(subset=["mean_low", "mean_high"])
        if len(panel) < 2:
            raise ValueError(f"Fewer than two complete paired observations for {module!r}")

        low = panel["mean_low"].to_numpy()
        high = panel["mean_high"].to_numpy()
        _, p_value = ttest_rel(high, low)
        n_up = int(np.sum(high > low))

        for low_value, high_value in zip(low, high):
            color = UP_COLOR if high_value > low_value else DOWN_COLOR
            ax.plot([0, 1], [low_value, high_value], color=color, lw=1.35,
                    marker="o", ms=4.0, alpha=0.9, zorder=2)

        means = np.array([low.mean(), high.mean()])
        ses = np.array([
            low.std(ddof=1) / np.sqrt(len(low)),
            high.std(ddof=1) / np.sqrt(len(high)),
        ])
        ax.errorbar([0, 1], means, yerr=ses, color=MEAN_COLOR, lw=2.2,
                    marker="o", ms=5.5, capsize=4, capthick=1.5, zorder=4)

        ax.set_xlim(-0.22, 1.22)
        ax.set_ylim(*padded_limits(np.r_[low, high]))
        ax.set_xticks([0, 1], ["low", "high"])
        ax.set_xlabel("Condition (within-subject)", labelpad=7)
        ax.set_ylabel("module score (per-sample mean)", labelpad=7)
        ax.grid(axis="y", color="#D9D9D9", lw=0.7, zorder=0)
        ax.spines[["top", "right"]].set_visible(False)
        ax.tick_params(axis="x", length=0)

        # Reserving title space keeps every statistical label above the data.
        ax.set_title(f"{metric}  {significance(p_value)}", pad=35, fontweight="bold")
        ax.text(
            0.5, 1.075,
            f"{source} · {n_up}/{len(panel)} ↑ · paired t p = {format_p(p_value)}",
            transform=ax.transAxes, ha="center", va="bottom", fontsize=8,
        )

    fig.subplots_adjust(left=0.105, right=0.985, bottom=0.09, top=0.875,
                        wspace=0.34, hspace=0.66)
    fig.savefig(OUTPUT_PDF, bbox_inches="tight")
    fig.savefig(OUTPUT_PNG, dpi=300, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    main()
