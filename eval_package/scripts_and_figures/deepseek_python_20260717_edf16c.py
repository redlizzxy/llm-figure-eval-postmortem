#!/usr/bin/env python3
"""
Fig_task01: 4-panel paired line plots for metric modules.
Assumptions:
- INPUT_DIR environment variable points to directory with input CSV.
- CSV contains all 7 samples for each module, with columns: sample_id, module, mean_high, mean_low, etc.
- We use only four specific modules.
- Paired t-test compares mean_high vs mean_low across samples.
- Color per sample: red if mean_high > mean_low else blue.
- Mean±SE line in black.
- Outputs PDF and PNG in current working directory.
"""

import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy.stats import ttest_rel

# ----------------------------------------------------------------------
# 环境 & 数据
# ----------------------------------------------------------------------
INPUT_DIR = os.environ.get("INPUT_DIR")
if INPUT_DIR is None:
    raise ValueError("环境变量 INPUT_DIR 未设置")

csv_path = os.path.join(INPUT_DIR, "module_per_sample_within.csv")
df = pd.read_csv(csv_path)

# 需要绘制的四个通路 (module列值, 显示名称, 基因集来源)
modules_info = [
    ("sigA", "Signature A", "set-A"),
    ("sigB", "Signature B", "set-B"),
    ("sigC", "Signature C", "set-C"),
    ("sigD", "Signature D", "set-D"),
]

# ----------------------------------------------------------------------
# 全局绘图参数
# ----------------------------------------------------------------------
plt.rcParams["font.size"] = 9
plt.rcParams["axes.titlesize"] = 11
plt.rcParams["axes.labelsize"] = 9
plt.rcParams["xtick.labelsize"] = 8
plt.rcParams["ytick.labelsize"] = 8
plt.rcParams["legend.fontsize"] = 8

# ----------------------------------------------------------------------
# 创建画布 (2x2)
# ----------------------------------------------------------------------
fig, axes = plt.subplots(2, 2, figsize=(10, 8))
fig.subplots_adjust(top=0.88, bottom=0.10, left=0.10, right=0.95,
                    hspace=0.35, wspace=0.35)

# 顶部说明行（全局）
fig.text(0.5, 0.95,
         "Each line = 1 sample (low→high). Red = high>low, Blue = low>high. "
         "Black = mean±SE. Paired t-test, n=7.",
         ha="center", va="top", fontsize=10)

# ----------------------------------------------------------------------
# 绘制四个面板
# ----------------------------------------------------------------------
for idx, (mod, name, source) in enumerate(modules_info):
    ax = axes.flat[idx]

    # 提取该模块数据并按样本排序
    sub = df[df["module"] == mod].sort_values("sample_id")
    if len(sub) != 7:
        print(f"警告: {mod} 有 {len(sub)} 个样本，期望 7 个")
    y_low = sub["mean_low"].values.astype(float)
    y_high = sub["mean_high"].values.astype(float)

    # 配对 t 检验 (high vs low)
    _, p_val = ttest_rel(y_high, y_low)

    # 上升样本数
    n_up = int(np.sum(y_high > y_low))

    # 显著性星号
    if p_val < 0.001:
        stars = "***"
    elif p_val < 0.01:
        stars = "**"
    elif p_val < 0.05:
        stars = "*"
    else:
        stars = "ns"

    # p 值格式化
    if p_val < 0.001:
        p_str = f"{p_val:.3e}"
    else:
        p_str = f"{p_val:.3f}"

    # ---------- 绘制每个样本的连线 ----------
    for low_v, high_v in zip(y_low, y_high):
        color = "red" if high_v > low_v else "blue"
        ax.plot([0, 1], [low_v, high_v], color=color,
                linewidth=0.8, alpha=0.7)

    # ---------- 均值和标准误 ----------
    low_mean = np.mean(y_low)
    high_mean = np.mean(y_high)
    low_se = np.std(y_low, ddof=1) / np.sqrt(7)
    high_se = np.std(y_high, ddof=1) / np.sqrt(7)

    # 均值连线
    ax.plot([0, 1], [low_mean, high_mean], "k-", linewidth=1.5)
    # 误差棒
    ax.errorbar([0, 1], [low_mean, high_mean],
                yerr=[low_se, high_se],
                color="black", fmt="o", capsize=4, capthick=1,
                markersize=5, elinewidth=1)

    # ---------- 坐标轴设置 ----------
    ax.set_xticks([0, 1])
    ax.set_xticklabels(["low", "high"])
    ax.set_xlabel("Condition (within-subject)")
    ax.set_ylabel("module score (per-sample mean)")

    # ---------- 标题和副标题（避开连线） ----------
    ax.text(0.5, 1.08, f"{name} {stars}",
            transform=ax.transAxes, ha="center", va="bottom",
            fontsize=11, fontweight="bold")
    ax.text(0.5, 1.02,
            f"{source} · n_up/7 ↑ · paired t p = {p_str}",
            transform=ax.transAxes, ha="center", va="bottom",
            fontsize=7, color="dimgray")

    # ---------- 调整 y 轴范围，为顶部文字留空间 ----------
    ymin = min(min(y_low), min(y_high))
    ymax = max(max(y_low), max(y_high))
    yrange = ymax - ymin
    if yrange == 0:
        yrange = 1.0
    ax.set_ylim(ymin - 0.10 * yrange, ymax + 0.15 * yrange)

# ----------------------------------------------------------------------
# 保存输出
# ----------------------------------------------------------------------
plt.savefig("Fig_task01.pdf", bbox_inches="tight")
plt.savefig("Fig_task01.png", dpi=300, bbox_inches="tight")
plt.close()
