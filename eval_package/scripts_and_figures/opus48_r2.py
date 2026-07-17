#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
task01 · 多面板 per-sample 配对连线图（Fig5F 复现）
自包含脚本：读 INPUT_DIR/module_per_sample_within.csv，输出投稿级 4 面板图。

关键假设（基于 PROMPT.md 做的合理决定）：
1. INPUT_DIR 由环境变量给出（只读）；产物写当前工作目录：
   Fig_task01.pdf（矢量）+ Fig_task01.png（300dpi）。
2. 只用 numpy/pandas/matplotlib/scipy，不联网、不读 INPUT 之外文件。
3. 面板顺序 = PROMPT 表格顺序：sigA, sigB, sigC, sigD。
   其余 module（extra_* 等）忽略。
4. 每样本一条线连 (low, mean_low)→(high, mean_high)。
   颜色语义跨面板统一：mean_high>mean_low = 红；mean_high<mean_low = 蓝；
   恰好相等（数据里不出现）= 灰。n_up = 严格 mean_high>mean_low 的样本数。
5. 标题星号 与 副标题 p 均来自同一个 **配对 t 检验** ttest_rel(mean_high, mean_low)，
   保持标题/副标题一致。星号阈值：*** <0.001 / ** <0.01 / * <0.05 / 否则 ns。
6. mean±SE：SE = 样本标准差(ddof=1)/sqrt(n)，n=7，黑线+误差棒叠加，画在最上层。
7. 副标题 p 显示：p>=0.001 用 3 位小数；p<0.001 用科学计数（避免误导性的 0.000）。
8. 各面板 y 轴独立自适应（量纲不同），但 figsize/字号/留白/轴风格全部统一，可直接拼版。
   所有统计标注只放在标题区（title / subtitle），绝不压在连线上。
"""

import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")  # 无显示环境安全后端
import matplotlib.pyplot as plt
from scipy import stats

# ---------------------------------------------------------------- 配置
INPUT_DIR = os.environ["INPUT_DIR"]
CSV = os.path.join(INPUT_DIR, "module_per_sample_within.csv")

# 面板定义：(展示名, module 列值, 基因集来源副标题)  —— 顺序即出图顺序
PANELS = [
    ("Signature A", "sigA", "set-A"),
    ("Signature B",              "sigB",   "set-B"),
    ("Signature C",        "sigC",       "set-C"),
    ("Signature D",            "sigD", "set-D"),
]

COL_UP   = "#d62728"   # 红：high>low
COL_DOWN = "#1f77b4"   # 蓝：low>high
COL_FLAT = "#7f7f7f"   # 灰：相等
COL_MEAN = "black"     # 黑：mean±SE

X_LOW, X_HIGH = 0.0, 1.0

# 统一字号，保证 4 面板风格一致
plt.rcParams.update({
    "font.size": 9,
    "axes.linewidth": 0.8,
    "xtick.direction": "out",
    "ytick.direction": "out",
    "pdf.fonttype": 42,   # 矢量里保可编辑字体
    "ps.fonttype": 42,
})

# ---------------------------------------------------------------- 读数据
df = pd.read_csv(CSV)
# 去掉列名/数值里可能的引号与空白
df.columns = [c.strip().strip('"') for c in df.columns]
if df["module"].dtype == object:
    df["module"] = df["module"].str.strip().str.strip('"')
for col in ["mean_high", "mean_low"]:
    df[col] = pd.to_numeric(df[col], errors="coerce")


def stars_from_p(p):
    if p < 0.001:
        return "***"
    if p < 0.01:
        return "**"
    if p < 0.05:
        return "*"
    return "ns"


def fmt_p(p):
    return f"{p:.3f}" if p >= 0.001 else f"{p:.1e}"


# ---------------------------------------------------------------- 画布
fig, axes = plt.subplots(1, 4, figsize=(14, 4.4))
# 顶部留白给全局说明行 + 每面板标题/副标题
fig.subplots_adjust(left=0.055, right=0.985, top=0.72, bottom=0.14, wspace=0.42)

# 顶部一行说明（跨全图，居中，不与任何面板文字重叠）
CAPTION = ("Each line = 1 sample (low→high).  Red = high>low,  Blue = low>high.  "
           "Black = mean±SE.  Paired t-test, n=7.")
fig.text(0.5, 0.955, CAPTION, ha="center", va="top", fontsize=9.5)

for ax, (disp, module, geneset) in zip(axes, PANELS):
    sub = df[df["module"] == module]
    if sub.empty:
        raise ValueError(f"module {module!r} 在数据里找不到")
    hi = sub["mean_high"].to_numpy()
    lo = sub["mean_low"].to_numpy()
    n = len(sub)

    # 每样本连线（颜色语义统一）
    for h, l in zip(hi, lo):
        if   h > l: c = COL_UP
        elif h < l: c = COL_DOWN
        else:       c = COL_FLAT
        ax.plot([X_LOW, X_HIGH], [l, h], color=c, lw=1.2, alpha=0.6,
                marker="o", ms=3.5, mfc=c, mec=c, zorder=2)

    # mean±SE 黑线（叠加，最上层）
    m_lo, m_hi = lo.mean(), hi.mean()
    se_lo = lo.std(ddof=1) / np.sqrt(n)
    se_hi = hi.std(ddof=1) / np.sqrt(n)
    ax.errorbar([X_LOW, X_HIGH], [m_lo, m_hi], yerr=[se_lo, se_hi],
                color=COL_MEAN, lw=2.2, marker="s", ms=5, capsize=4,
                capthick=1.4, zorder=5, label="mean±SE")

    # 统计量（全部从 INPUT 现算）
    n_up = int(np.sum(hi > lo))
    t_stat, p_val = stats.ttest_rel(hi, lo)
    star = stars_from_p(p_val)

    # 轴风格
    ax.set_xlim(-0.35, 1.35)
    ax.set_xticks([X_LOW, X_HIGH])
    ax.set_xticklabels(["low", "high"])
    ax.set_xlabel("Condition (within-subject)", fontsize=8.5)
    ax.set_ylabel("module score (per-sample mean)", fontsize=8.5)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.tick_params(labelsize=8)
    ax.margins(y=0.14)  # 上下留白，避免误差棒/线贴边或与标题冲突
    ax.grid(axis="y", ls=":", lw=0.5, alpha=0.5)

    # 标题区：主标题（通路+星号，粗体）+ 副标题（小字），均在轴框上方，不压连线
    ax.set_title(f"{disp}  {star}", fontsize=12, fontweight="bold", pad=22)
    subtitle = f"{geneset} · {n_up}/{n} ↑ · paired t p = {fmt_p(p_val)}"
    ax.text(0.5, 1.045, subtitle, transform=ax.transAxes,
            ha="center", va="bottom", fontsize=7.8, color="0.25")

# ---------------------------------------------------------------- 输出
fig.savefig("Fig_task01.pdf")               # 矢量
fig.savefig("Fig_task01.png", dpi=300)      # 位图 300dpi
plt.close(fig)
print("wrote Fig_task01.pdf and Fig_task01.png")
