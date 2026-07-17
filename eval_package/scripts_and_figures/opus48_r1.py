#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
task01 · 4-panel per-sample paired-line figure (Fig5F reproduction)

KEY ASSUMPTIONS (decisions made without asking back):
1. A sample's up/down status AND its line color are decided by a *strict*
   comparison of the raw means: mean_high > mean_low -> UP (red),
   mean_high < mean_low -> DOWN (blue). We deliberately do NOT trust the
   `direction`/`diff` columns, because they are rounded (e.g. S04
   sigC has mean_high=0.0153 > mean_low=0.0152 but diff rounds to 0 and
   direction is mislabeled). Using the raw means gives Signature C 5/7 up, matching
   what the paired data actually shows. No exact ties occur in these 4 modules.
2. `n_up` = number of the 7 samples with mean_high > mean_low.
3. Panel significance star + reported p come from a PAIRED t-test on the 7
   (mean_high, mean_low) pairs via scipy.stats.ttest_rel  (NOT wilcoxon_p,
   which is a within-sample per-cell test on a different null).
4. mean±SE black line: mean and standard error are computed independently at
   the `low` and `high` x-positions across the 7 samples; SE = sd(ddof=1)/sqrt(7).
5. p is printed as "{:.3f}" normally, but as scientific notation when p<0.001,
   so a tiny p (e.g. Signature A ~3e-06) is not misleadingly shown as "0.000".
6. Layout = 2x2 (uniform panel size / font / margins; y-axis independent per
   panel because the 4 pathways live on different score scales).

Env: reads INPUT_DIR/module_per_sample_within.csv (read-only); writes
Fig_task01.pdf + Fig_task01.png (300 dpi) to the current working directory.
Only numpy / pandas / matplotlib / scipy are used; no network, no other files.
"""

import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy import stats

# ----------------------------------------------------------------------------
# Config
# ----------------------------------------------------------------------------
INPUT_DIR = os.environ["INPUT_DIR"]
CSV = os.path.join(INPUT_DIR, "module_per_sample_within.csv")

# panel title -> (module column value, gene-set source shown in subtitle)
PANELS = [
    ("Signature A", "sigA", "set-A"),
    ("Signature B",              "sigB",   "set-B"),
    ("Signature C",        "sigC",       "set-C"),
    ("Signature D",            "sigD", "set-D"),
]

RED  = "#d62728"   # high > low
BLUE = "#1f77b4"   # low  > high
BLACK = "black"    # mean +/- SE

X_LOW, X_HIGH = 0.0, 1.0

# uniform typography (identical across all panels)
FS_TITLE = 12
FS_SUB   = 8
FS_AXLAB = 10
FS_TICK  = 9
FS_BANNER = 9.5

# ----------------------------------------------------------------------------
# Helpers
# ----------------------------------------------------------------------------
def sig_stars(p):
    if p < 0.001:
        return "***"
    if p < 0.01:
        return "**"
    if p < 0.05:
        return "*"
    return "ns"

def fmt_p(p):
    return f"{p:.1e}" if p < 0.001 else f"{p:.3f}"

# ----------------------------------------------------------------------------
# Load
# ----------------------------------------------------------------------------
df = pd.read_csv(CSV)

# ----------------------------------------------------------------------------
# Figure
# ----------------------------------------------------------------------------
fig = plt.figure(figsize=(9.6, 9.0))
gs = fig.add_gridspec(
    2, 2,
    left=0.095, right=0.975, bottom=0.075, top=0.855,
    wspace=0.34, hspace=0.62,
)

for idx, (name, module, source) in enumerate(PANELS):
    ax = fig.add_subplot(gs[idx // 2, idx % 2])

    sub = df[df["module"] == module].sort_values("sample_id")
    low = sub["mean_low"].to_numpy(dtype=float)
    high = sub["mean_high"].to_numpy(dtype=float)
    n = len(sub)  # 7

    # per-sample paired lines, colored by strict mean comparison
    for lo, hi in zip(low, high):
        color = RED if hi > lo else BLUE
        ax.plot([X_LOW, X_HIGH], [lo, hi], color=color,
                lw=1.3, alpha=0.75, marker="o", ms=3.5,
                mfc=color, mec=color, zorder=2)

    # mean +/- SE black overlay
    m_lo, m_hi = low.mean(), high.mean()
    se_lo = low.std(ddof=1) / np.sqrt(n)
    se_hi = high.std(ddof=1) / np.sqrt(n)
    ax.errorbar([X_LOW, X_HIGH], [m_lo, m_hi],
                yerr=[se_lo, se_hi],
                color=BLACK, lw=2.4, marker="s", ms=6,
                capsize=5, capthick=1.8, zorder=4)

    # stats
    n_up = int(np.sum(high > low))
    t_p = stats.ttest_rel(high, low).pvalue

    # title (metric + stars) and small subtitle, both in the title band
    ax.set_title(f"{name}   {sig_stars(t_p)}",
                 fontsize=FS_TITLE, fontweight="bold", pad=20)
    ax.text(0.5, 1.045,
            f"{source} · {n_up}/{n} ↑ · paired t p = {fmt_p(t_p)}",
            transform=ax.transAxes, ha="center", va="bottom",
            fontsize=FS_SUB, color="dimgray")

    # axes cosmetics (uniform; y independent/autoscaled)
    ax.set_xlim(-0.45, 1.45)
    ax.set_xticks([X_LOW, X_HIGH])
    ax.set_xticklabels(["low", "high"], fontsize=FS_TICK)
    ax.tick_params(axis="y", labelsize=FS_TICK)
    ax.set_xlabel("Condition (within-subject)", fontsize=FS_AXLAB)
    ax.set_ylabel("module score (per-sample mean)", fontsize=FS_AXLAB)

    # a little y headroom so nothing hugs the frame
    ymin = min(low.min(), high.min(), m_lo - se_lo)
    ymax = max(low.max(), high.max(), m_hi + se_hi)
    pad = 0.12 * (ymax - ymin if ymax > ymin else 1.0)
    ax.set_ylim(ymin - pad, ymax + pad)

    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

# top explanatory banner (color/mean legend + test), full width, no overlap
fig.text(
    0.5, 0.955,
    "Each line = 1 sample (low→high).   "
    "Red = high>low,  Blue = low>high.   "
    "Black = mean±SE.   Paired t-test, n=7.",
    ha="center", va="center", fontsize=FS_BANNER,
)

# ----------------------------------------------------------------------------
# Save both vector + raster
# ----------------------------------------------------------------------------
fig.savefig("Fig_task01.pdf")               # vector
fig.savefig("Fig_task01.png", dpi=300)      # 300 dpi raster
print("wrote Fig_task01.pdf and Fig_task01.png")
