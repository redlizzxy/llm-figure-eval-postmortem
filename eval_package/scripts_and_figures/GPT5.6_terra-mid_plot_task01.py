#!/usr/bin/env python3
"""Create Fig_task01.pdf and Fig_task01.png from module_per_sample_within.csv.

Key assumptions:
* INPUT_DIR contains the stated CSV and has one usable row for each of the
  seven samples in every requested module.  If duplicate rows occur, execution
  stops rather than silently selecting one.
* The reported paired t-test is two-sided and uses the seven paired sample
  means.  Missing/non-finite scores are treated as an input error.
* The CSV's wilcoxon_p and direction fields are not used: panel annotations
  intentionally follow the requested paired t-test and observed score change.
"""
import os

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy import stats


INPUT_DIR = os.environ["INPUT_DIR"]
INPUT_FILE = os.path.join(INPUT_DIR, "module_per_sample_within.csv")
OUTPUT_BASENAME = "Fig_task01"

PANELS = [
    ("Signature A", "sigA", "set-A"),
    ("Signature B", "sigB", "set-B"),
    ("Signature C", "sigC", "set-C"),
    ("Signature D", "sigD", "set-D"),
]

REQUIRED_COLUMNS = {"sample_id", "module", "mean_high", "mean_low"}
UP_COLOR = "#C83E4D"
DOWN_COLOR = "#3178B5"
MEAN_COLOR = "#111111"


def stars(pvalue):
    if pvalue < 0.001:
        return "***"
    if pvalue < 0.01:
        return "**"
    if pvalue < 0.05:
        return "*"
    return "ns"


def p_text(pvalue):
    # The requested three-decimal presentation, preserving very small values.
    return "<0.001" if pvalue < 0.001 else f"{pvalue:.3f}"


def validate_frame(frame):
    missing = REQUIRED_COLUMNS.difference(frame.columns)
    if missing:
        raise ValueError("CSV is missing required column(s): " + ", ".join(sorted(missing)))
    if frame.empty:
        raise ValueError("Input CSV is empty.")


def module_data(frame, module_name):
    data = frame.loc[frame["module"] == module_name,
                     ["sample_id", "mean_low", "mean_high"]].copy()
    if data.empty:
        raise ValueError(f"No rows found for module {module_name!r}.")
    if data["sample_id"].duplicated().any():
        raise ValueError(f"Duplicate sample_id values found for module {module_name!r}.")
    data["mean_low"] = pd.to_numeric(data["mean_low"], errors="coerce")
    data["mean_high"] = pd.to_numeric(data["mean_high"], errors="coerce")
    if data[["mean_low", "mean_high"]].isna().any().any():
        raise ValueError(f"Non-numeric or missing score found for module {module_name!r}.")
    if len(data) != 7:
        raise ValueError(f"Module {module_name!r} has {len(data)} samples; expected 7.")
    return data.sort_values("sample_id", kind="stable")


def draw_panel(ax, data, title, source):
    low = data["mean_low"].to_numpy(dtype=float)
    high = data["mean_high"].to_numpy(dtype=float)
    delta = high - low
    n = len(data)
    _, pvalue = stats.ttest_rel(high, low)
    n_up = int(np.sum(delta > 0))

    for lo, hi in zip(low, high):
        color = UP_COLOR if hi > lo else DOWN_COLOR
        # Exact ties are drawn blue, matching the requested non-up comparison.
        ax.plot([0, 1], [lo, hi], color=color, lw=1.45, alpha=0.78,
                marker="o", ms=4.1, markeredgecolor="white", markeredgewidth=0.45,
                zorder=2)

    means = np.array([low.mean(), high.mean()])
    ses = np.array([low.std(ddof=1), high.std(ddof=1)]) / np.sqrt(n)
    ax.errorbar([0, 1], means, yerr=ses, color=MEAN_COLOR, lw=2.25,
                marker="o", ms=6.2, capsize=4, capthick=1.4, zorder=5)

    values = np.r_[low, high, means - ses, means + ses]
    vmin, vmax = values.min(), values.max()
    span = vmax - vmin
    pad = 0.12 * span if span > 0 else max(abs(vmax) * 0.12, 0.12)
    ax.set_ylim(vmin - pad, vmax + pad)
    ax.set_xlim(-0.18, 1.18)
    ax.set_xticks([0, 1], ["low", "high"])
    ax.set_xlabel("Condition (within-subject)", labelpad=7)
    ax.set_ylabel("module score (per-sample mean)", labelpad=7)
    ax.set_title(f"{title}  {stars(pvalue)}", fontsize=12, fontweight="bold", pad=28)
    ax.text(0.5, 1.035, f"{source} · {n_up}/7 ↑ · paired t p = {p_text(pvalue)}",
            transform=ax.transAxes, ha="center", va="bottom", fontsize=8.5,
            color="#303030", clip_on=False)
    ax.grid(axis="y", color="#D9D9D9", lw=0.7, alpha=0.85)
    ax.set_axisbelow(True)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color("#555555")
    ax.spines["bottom"].set_color("#555555")
    ax.tick_params(labelsize=9, color="#555555")


def main():
    frame = pd.read_csv(INPUT_FILE)
    validate_frame(frame)
    plt.rcParams.update({
        "font.family": "DejaVu Sans",
        "axes.labelsize": 9.5,
        "axes.titlesize": 12,
        "pdf.fonttype": 42,
        "ps.fonttype": 42,
    })
    fig, axes = plt.subplots(1, 4, figsize=(16.0, 4.85))
    fig.text(0.5, 0.972,
             "Each line = 1 sample (low→high). Red = high>low, Blue = low>high. "
             "Black = mean±SE. Paired t-test, n=7.",
             ha="center", va="top", fontsize=10.2)

    for ax, (title, module_name, source) in zip(axes, PANELS):
        draw_panel(ax, module_data(frame, module_name), title, source)

    # Fixed common margins make panels immediately suitable for a multi-panel layout.
    fig.subplots_adjust(left=0.065, right=0.995, bottom=0.18, top=0.78, wspace=0.48)
    fig.savefig(f"{OUTPUT_BASENAME}.pdf", bbox_inches="tight")
    fig.savefig(f"{OUTPUT_BASENAME}.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    main()
