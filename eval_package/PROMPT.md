# PROMPT · task01 多面板配对连线图（the reference figure 复现）

你是一名科研绘图助手。请写**一个自包含的 Python 脚本**，生成一张投稿级 4 面板图。不要反问，基于给定信息做合理决定，把关键假设写在脚本顶部注释里。

## 环境约定
- 脚本会在某目录里被 `python3` 直接运行；输入数据在环境变量 `INPUT_DIR` 指向的目录（只读）：`import os; INPUT_DIR=os.environ["INPUT_DIR"]`。
- 只用 `numpy pandas matplotlib scipy`；不要联网、不要读 INPUT 之外的文件。
- 产物写到**当前工作目录**：`Fig_task01.pdf`（矢量）+ `Fig_task01.png`（300dpi）两版本。

## 输入数据
`INPUT_DIR/module_per_sample_within.csv`，列：
`sample_id, module, n_high, n_low, mean_high, mean_low, diff, wilcoxon_p, direction`
- 7 个 sample（sample_id），每个 sample 每个 module 一行。
- `mean_high` / `mean_low` = 该样本内 cond-high / cond-low 单核细胞的 module score 均值。
- 用到的 4 个代谢通路 module（其余 module 忽略）：

| 面板通路名 | module 列值 | 基因集来源（写进副标题） |
|---|---|---|
| Signature A | `sigA` | set-A |
| Signature B | `sigB` | set-B |
| Signature C | `sigC` | set-C |
| Signature D | `sigD` | set-D |

## 要画什么
**4 面板**（横排 1×4 或 2×2，自行择优，但各面板尺寸/轴风格必须统一），每面板一个通路的 **per-sample 配对连线图**：
- x 轴两个位置：`low`、`high`；y 轴 = module score。
- **每个 sample 画一条线**，连 (low, mean_low) → (high, mean_high)，共 7 条。
- **颜色语义（跨全部面板统一）**：`mean_high > mean_low` 的样本线 = **红**；`mean_high < mean_low` = **蓝**。
- 叠加一条**黑色 mean±SE 线**：在 low、high 两点画 7 个样本的均值 ± 标准误，误差棒 + 连线。
- 每面板**标题** = 通路名 + 显著性星号（`***` p<0.001 / `**` <0.01 / `*` <0.05 / 否则 `ns`）。
- 每面板**副标题**（小字）= `基因集来源 · n_up/7 ↑ · paired t p = X.XXX`。
  - `n_up` = 7 个样本里 `mean_high > mean_low` 的个数。
  - `p` = 对 7 个样本的 (mean_high, mean_low) 做**配对 t 检验**（`scipy.stats.ttest_rel`）。
- 图顶部一行**说明**：`Each line = 1 sample (low→high). Red = high>low, Blue = low>high. Black = mean±SE. Paired t-test, n=7.`

## 硬性要求
1. **任何文字不得重叠**：标题、副标题、轴标签、p 值、说明行。
2. **统计标注（星号/p/n_up）放在标题区，绝不压在连线上**。
3. 配色语义正确且跨面板一致（红=up / 蓝=down / 黑=mean）。
4. 各面板 y 轴标签统一 `module score (per-sample mean)`，x 轴 `Condition (within-subject)`。
5. 每面板 **y 轴独立自适应**（各通路量纲不同），但**面板尺寸、字号、留白统一**，可直接拼版。
6. 只输出**一个完整可直接运行的脚本**，顶部注释写清关键假设。
