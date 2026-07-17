#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
关键假设：
1. CSV 文件包含列：sample_id, module, n_high, n_low, mean_high, mean_low, diff, wilcoxon_p, direction
2. 每个 sample_id 在每个 module 下恰有一行数据（7 个样本）。
3. 只使用四个指定的 module：sigA, sigB, sigC, sigD。
4. 样本间配对 t 检验基于每个样本的 mean_high 与 mean_low 成对计算。
5. 标准误 (SE) = 样本标准差 / sqrt(样本数)，样本数 n = 7。
6. 颜色规则：mean_high > mean_low 的样本连线为红色，反之为蓝色（严格不等，无相等情况）。
7. 图形布局为 2×2，各子图尺寸一致，y 轴独立自适应。
8. 脚本在环境变量 INPUT_DIR 指向的目录下读取 CSV，产物写入当前工作目录。
"""

import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy import stats

# ---- 读取数据 ----
INPUT_DIR = os.environ["INPUT_DIR"]
file_path = os.path.join(INPUT_DIR, "module_per_sample_within.csv")
df = pd.read_csv(file_path)

# ---- 定义四通路 ----
module_map = {
    "sigA": ("Signature A", "set-A"),
    "sigB": ("Signature B", "set-B"),
    "sigC": ("Signature C", "set-C"),
    "sigD": ("Signature D", "set-D"),
}
module_list = list(module_map.keys())  # 保持顺序

# ---- 提取每个通路的数据并计算统计量 ----
results = {}  # module_name -> dict with data, p, n_up, means, ses
for mod in module_list:
    sub = df[df["module"] == mod].copy()
    if sub.empty:
        raise ValueError(f"Module {mod} not found in data.")
    # 按 sample_id 排序以保证配对顺序一致
    sub = sub.sort_values("sample_id").reset_index(drop=True)
    # 配对 t 检验
    t_stat, p_val = stats.ttest_rel(sub["mean_high"], sub["mean_low"])
    # n_up: mean_high > mean_low 的个数
    n_up = np.sum(sub["mean_high"] > sub["mean_low"])
    # 全体均值与标准误
    mean_low = sub["mean_low"].mean()
    mean_high = sub["mean_high"].mean()
    se_low = sub["mean_low"].std(ddof=1) / np.sqrt(len(sub))
    se_high = sub["mean_high"].std(ddof=1) / np.sqrt(len(sub))
    results[mod] = {
        "data": sub,
        "p": p_val,
        "n_up": n_up,
        "mean_low": mean_low,
        "mean_high": mean_high,
        "se_low": se_low,
        "se_high": se_high,
    }

# ---- 绘图 ----
fig, axes = plt.subplots(2, 2, figsize=(10, 10))
# 调整顶部空间放置说明文字，并调整子图间距
fig.subplots_adjust(top=0.92, bottom=0.1, left=0.1, right=0.95,
                    hspace=0.35, wspace=0.3)

# 顶部说明行
fig.text(0.5, 0.97, "Each line = 1 sample (low→high). Red = high>low, Blue = low>high. Black = mean±SE. Paired t-test, n=7.",
         ha="center", va="top", fontsize=10, transform=fig.transFigure)

# 遍历四个子图
for idx, mod in enumerate(module_list):
    ax = axes[idx // 2, idx % 2]
    res = results[mod]
    sub = res["data"]
    # x 坐标
    x_low, x_high = 0, 1
    # 每个样本画线
    for _, row in sub.iterrows():
        color = "red" if row["mean_high"] > row["mean_low"] else "blue"
        ax.plot([x_low, x_high], [row["mean_low"], row["mean_high"]],
                color=color, alpha=0.7, linewidth=1.2, solid_capstyle="round")
    # 黑色 mean ± SE 连线
    ax.plot([x_low, x_high], [res["mean_low"], res["mean_high"]],
            color="black", linewidth=2, label="mean")
    # 误差棒（只画垂直方向，使用 errorbar）
    ax.errorbar(x_low, res["mean_low"], yerr=res["se_low"],
                fmt='o', color='black', capsize=5, capthick=1.5, markersize=6)
    ax.errorbar(x_high, res["mean_high"], yerr=res["se_high"],
                fmt='o', color='black', capsize=5, capthick=1.5, markersize=6)

    # 设置 x 轴刻度及标签
    ax.set_xticks([x_low, x_high])
    ax.set_xticklabels(["low", "high"])
    ax.set_xlabel("Condition (within-subject)", fontsize=9)

    # y 轴标签（只对左侧子图显示，但为了统一所有子图都加，不影响）
    ax.set_ylabel("module score (per-sample mean)", fontsize=9)

    # 自适应 y 轴范围，加边距
    y_min = min(sub["mean_low"].min(), sub["mean_high"].min()) - 0.05 * max(sub["mean_high"].max() - sub["mean_low"].min(), 1)
    y_max = max(sub["mean_low"].max(), sub["mean_high"].max()) + 0.05 * max(sub["mean_high"].max() - sub["mean_low"].min(), 1)
    ax.set_ylim(y_min, y_max)

    # 标题（通路名 + 显著性星号）
    p = res["p"]
    if p < 0.001:
        stars = "***"
    elif p < 0.01:
        stars = "**"
    elif p < 0.05:
        stars = "*"
    else:
        stars = "ns"
    title = f"{module_map[mod][0]} {stars}"
    ax.set_title(title, fontsize=11, fontweight='bold', pad=10)

    # 副标题（基因集来源 · n_up/7 ↑ · paired t p = X.XXX）
    # p 值格式化：保留三位小数，若小于0.001则显示 "<0.001"
    if p < 0.001:
        p_str = "<0.001"
    else:
        p_str = f"{p:.3f}"
    subtitle = f"{module_map[mod][1]} · {res['n_up']}/7 ↑ · paired t p = {p_str}"
    ax.text(0.5, 0.92, subtitle, transform=ax.transAxes,
            ha='center', va='bottom', fontsize=8, color='black')

# 保存
plt.savefig("Fig_task01.pdf", format="pdf", dpi=300, bbox_inches="tight")
plt.savefig("Fig_task01.png", format="png", dpi=300, bbox_inches="tight")
plt.close()