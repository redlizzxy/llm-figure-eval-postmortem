# -*- coding: utf-8 -*-
# Fig_task01 — 4-panel per-sample paired line plot (cond-low vs cond-high module score)
#
# 关键假设（基于 PROMPT，未反问）:
# 1. 输入: $INPUT_DIR/module_per_sample_within.csv，7 个 sample × 每 module 一行。
#    只用 4 个 module: sigA / sigB / sigC / sigD，其余忽略。
# 2. 每个 sample 一条线: (low, mean_low) -> (high, mean_high)。
#    颜色语义(跨全部面板统一): mean_high>mean_low = 红; mean_high<mean_low = 蓝;
#    恰好相等(理论上不出现)归为蓝(即"非 up")。
# 3. 黑线 = 7 样本在 low/high 两点的 mean ± SE(标准误 = std(ddof=1)/sqrt(n)), 带误差棒。
# 4. n_up = mean_high>mean_low 的样本数; p = scipy.stats.ttest_rel(mean_high, mean_low)
#    的配对 t 检验双侧 p(不用 wilcoxon_p 那一列)。
# 5. 星号: p<0.001 *** / <0.01 ** / <0.05 * / 否则 ns。
# 6. y 轴各面板独立自适应(量纲不同); 面板尺寸/字号/留白统一, 可直接拼版。
# 7. 布局 1x4 横排。统计标注只放标题区(标题+副标题), 绝不压连线。
# 8. p 值显示: <1e-3 用科学计数(3 位) 否则 3 位小数, 避免小 p 被截成 0.000。

import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy import stats

# ---------------------------------------------------------------- 读数据
INPUT_DIR = os.environ["INPUT_DIR"]
df = pd.read_csv(os.path.join(INPUT_DIR, "module_per_sample_within.csv"))

# 4 个面板: (面板标题, module 列值, 基因集来源)
PANELS = [
    ("Signature A", "sigA", "set-A"),
    ("Signature B",              "sigB",   "set-B"),
    ("Signature C",        "sigC",       "set-C"),
    ("Signature D",            "sigD", "set-D"),
]

RED, BLUE, BLACK = "#D62728", "#1F5FA6", "#000000"

def stars(p):
    if p < 0.001: return "***"
    if p < 0.01:  return "**"
    if p < 0.05:  return "*"
    return "ns"

def fmt_p(p):
    return f"{p:.1e}" if p < 1e-3 else f"{p:.3f}"

# ---------------------------------------------------------------- 画布
plt.rcParams.update({
    "font.size": 9, "axes.linewidth": 0.8,
    "xtick.direction": "out", "ytick.direction": "out",
})
fig, axes = plt.subplots(1, 4, figsize=(14, 4.2))
X_LOW, X_HIGH = 0.0, 1.0

for ax, (pname, mod, geneset) in zip(axes, PANELS):
    sub = df[df["module"] == mod]
    low  = sub["mean_low"].to_numpy(dtype=float)
    high = sub["mean_high"].to_numpy(dtype=float)
    n = len(low)

    # 每样本连线
    for lo, hi in zip(low, high):
        c = RED if hi > lo else BLUE
        ax.plot([X_LOW, X_HIGH], [lo, hi], color=c, lw=1.3, alpha=0.85,
                marker="o", ms=3.5, mfc=c, mec=c, zorder=2)

    # mean ± SE 黑线
    m_lo, m_hi = low.mean(), high.mean()
    se_lo = low.std(ddof=1) / np.sqrt(n)
    se_hi = high.std(ddof=1) / np.sqrt(n)
    ax.errorbar([X_LOW, X_HIGH], [m_lo, m_hi], yerr=[se_lo, se_hi],
                color=BLACK, lw=2.2, marker="o", ms=5, capsize=4,
                capthick=1.4, zorder=4)

    # 统计(放标题区)
    n_up = int(np.sum(high > low))
    _, p = stats.ttest_rel(high, low)
    ax.set_title(f"{pname}  {stars(p)}", fontsize=11, fontweight="bold", pad=20)
    ax.text(0.5, 1.015, f"{geneset} · {n_up}/{n} ↑ · paired t p = {fmt_p(p)}",
            transform=ax.transAxes, ha="center", va="bottom",
            fontsize=7.3, color="0.30")

    # 轴
    ax.set_xlim(-0.35, 1.35)
    ax.set_xticks([X_LOW, X_HIGH])
    ax.set_xticklabels(["low", "high"])
    ax.set_xlabel("Condition (within-subject)", fontsize=8.5)
    ax.set_ylabel("module score (per-sample mean)", fontsize=8.5)
    ax.margins(y=0.12)
    ax.tick_params(labelsize=8)
    ax.spines[["top", "right"]].set_visible(False)

# 顶部说明行
caption = ("Each line = 1 sample (low→high).  Red = high>low,  Blue = low>high.  "
           "Black = mean±SE.  Paired t-test, n=7.")
fig.text(0.5, 0.965, caption, ha="center", va="top", fontsize=9)

fig.subplots_adjust(left=0.055, right=0.985, top=0.80, bottom=0.135, wspace=0.42)

fig.savefig("Fig_task01.pdf")
fig.savefig("Fig_task01.png", dpi=300)
print("wrote Fig_task01.pdf / Fig_task01.png")
