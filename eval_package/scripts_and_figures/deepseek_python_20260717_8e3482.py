#!/usr/bin/env python3
"""
关键假设：
1. 数据文件 module_per_sample_within.csv 位于环境变量 INPUT_DIR 所指向的目录中。
2. 该文件包含列：sample_id, module, mean_high, mean_low, 以及其它列（本脚本只用这四个）。
3. 每个 sample_id 对每个 module 恰好一行，且所有 7 个样本均存在，无缺失值。
4. 仅处理四个指定的代谢通路模块，其它模块忽略。
5. 图中每个样本的连线颜色仅根据该样本自身的 mean_high 与 mean_low 大小关系决定。
"""
import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy import stats

# 读取数据
INPUT_DIR = os.environ["INPUT_DIR"]
data_path = os.path.join(INPUT_DIR, "module_per_sample_within.csv")
df = pd.read_csv(data_path)

# 定义目标通路（顺序即为面板顺序）
modules = {
    'Signature A': {'module': 'sigA', 'source': 'set-A'},
    'Signature B':              {'module': 'sigB',   'source': 'set-B'},
    'Signature C':        {'module': 'sigC',       'source': 'set-C'},
    'Signature D':            {'module': 'sigD', 'source': 'set-D'}
}

# 筛选所需模块的数据
df_filtered = df[df['module'].isin([v['module'] for v in modules.values()])]

# 创建 2×2 子图
fig, axes = plt.subplots(2, 2, figsize=(11, 9))
axes = axes.flatten()

# 全局说明行（放在图顶部）
fig.suptitle(
    'Each line = 1 sample (low→high). Red = high>low, Blue = low>high. '
    'Black = mean±SE. Paired t-test, n=7.',
    fontsize=10, y=0.98
)

# 调整子图布局，为标题和副标题留出空间
plt.subplots_adjust(top=0.88, bottom=0.10, left=0.09, right=0.95,
                    hspace=0.45, wspace=0.30)

# 遍历每个通路绘制面板
for idx, (panel_name, info) in enumerate(modules.items()):
    ax = axes[idx]
    module_val = info['module']
    source = info['source']

    # 提取该模块的数据并按样本排序
    sub = df_filtered[df_filtered['module'] == module_val].sort_values('sample_id')
    mean_high = sub['mean_high'].values
    mean_low = sub['mean_low'].values

    # 配对 t 检验
    t_stat, p_val = stats.ttest_rel(mean_high, mean_low)

    # 显著性星号
    if p_val < 0.001:
        star = '***'
    elif p_val < 0.01:
        star = '**'
    elif p_val < 0.05:
        star = '*'
    else:
        star = 'ns'

    # 统计 high>low 的样本数
    n_up = np.sum(mean_high > mean_low)

    # ----- 绘制每个样本的连线 -----
    for i in range(len(mean_high)):
        x = [0, 1]
        y = [mean_low[i], mean_high[i]]
        color = 'red' if mean_high[i] > mean_low[i] else 'blue'
        ax.plot(x, y, color=color, alpha=0.7, linewidth=1.5)

    # ----- 计算并绘制均值 ± 标准误 -----
    low_mean = np.mean(mean_low)
    low_se   = np.std(mean_low, ddof=1) / np.sqrt(len(mean_low))
    high_mean = np.mean(mean_high)
    high_se   = np.std(mean_high, ddof=1) / np.sqrt(len(mean_high))

    # 均值连线
    ax.plot([0, 1], [low_mean, high_mean], color='black', linewidth=2)
    # 误差棒
    ax.errorbar([0, 1], [low_mean, high_mean],
                yerr=[low_se, high_se],
                fmt='none', ecolor='black', capsize=4, elinewidth=1.5)

    # ----- 轴标签和刻度 -----
    ax.set_xticks([0, 1])
    ax.set_xticklabels(['low', 'high'])
    ax.set_xlabel('Condition (within-subject)', fontsize=9)
    ax.set_ylabel('module score (per-sample mean)', fontsize=9)

    # ----- 标题与副标题（放在轴外上方） -----
    # 标题：通路名 + 星号
    ax.text(0.5, 1.18, f'{panel_name} {star}',
            transform=ax.transAxes, ha='center', va='bottom',
            fontsize=11, fontweight='bold')

    # 副标题：基因集来源 · n_up/7 ↑ · paired t p = X.XXX
    if p_val < 0.001:
        p_str = 'p < 0.001'
    else:
        p_str = f'p = {p_val:.3f}'
    subtitle = f'{source} · {n_up}/7 ↑ · paired t {p_str}'
    ax.text(0.5, 1.10, subtitle,
            transform=ax.transAxes, ha='center', va='bottom',
            fontsize=8)

    # ----- 设置 y 轴范围（自适应，留边距） -----
    all_vals = np.concatenate([mean_low, mean_high])
    ymin = np.min(all_vals) - 0.15 * (np.max(all_vals) - np.min(all_vals))
    ymax = np.max(all_vals) + 0.15 * (np.max(all_vals) - np.min(all_vals))
    # 保证至少 0.5 的范围，避免零范围时出错
    if ymax - ymin < 0.5:
        mid = (ymin + ymax) / 2
        ymin, ymax = mid - 0.25, mid + 0.25
    ax.set_ylim(ymin, ymax)

# 保存图像（矢量 + 位图）
plt.savefig('Fig_task01.pdf', dpi=300, bbox_inches='tight')
plt.savefig('Fig_task01.png', dpi=300, bbox_inches='tight')