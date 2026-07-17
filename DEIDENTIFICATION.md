# De-identification / 脱敏说明

## English

**This benchmark is de-identified from a real, delivered production task — not synthetic toy data, and not random numbers.**

The task (`task01`) originates from an actual multi-omics figure that was produced, delivered, and **signed off by the project's principal investigator (PI)**. To publish it without disclosing any unpublished research, the data and all domain labels were **de-identified**, not fabricated:

- **Structure-preserving transform, not random generation.** Each metric's per-subject values were passed through a **fixed affine map** `x → a·x + b` (deterministic constants, no RNG). A paired t-test is invariant to an affine transform of paired values, so **the number of "up" subjects (`n_up`) and every paired-t p-value are preserved exactly** (verified: identical before and after). The y-axis utilization metric that drives the whole finding is a ratio and is likewise preserved. What changes is the absolute values and the biological identity.
- **Label neutralization.** Pathway/gene/group names (e.g. domain-specific signature names, the grouping variable, data-source labels) were mechanically replaced with neutral tokens (`Signature A–D`, `set-A–D`, `Condition (within-subject)`, `S01–S07`). Sample accessions were renamed to `S01–S07`.
- **Scripts unchanged in logic.** The 12 model submissions are the models' verbatim plotting logic; **only domain-identifying string literals were replaced**. Every rendering defect the audit reports (axis flattening, unsubstituted placeholder, missing markers) lives in the plotting logic, not the labels, so all defects reproduce identically on the de-identified data.
- **No original figure or raw values shipped.** The delivered reference figure and the real per-subject values are **not** in this repository. The `GOLD/REFERENCE_deidentified.*` figure is regenerated from the de-identified data.

The mapping between neutral tokens and the real domain is withheld, so the real identities are not recoverable from this repository.

**Why this matters for the article:** the point is that this evaluation grew out of **genuine, PI-approved real-world use**, not a contrived toy — that is what makes the failure mode it uncovered worth reporting. De-identification preserves that provenance while protecting unpublished work.

---

## 中文

**本评测是从一个真实、已交付的生产任务脱敏而来——不是合成玩具数据，也不是随机数。**

任务（`task01`）源自一张真实的多组学图件，它被实际产出、交付，并**经项目负责人（PI）认可**。为在不泄露任何未发表研究的前提下公开，数据与所有领域标签是**脱敏**的，不是编造的：

- **保结构变换，非随机生成。** 每个指标的逐样本数值经过一个**固定仿射映射** `x → a·x + b`（确定性常数，无随机）。配对 t 检验对配对数据的仿射变换不变，因此**"上升"样本数（`n_up`）与每个配对 t 的 p 值完全保留**（已验证：脱敏前后一致）。驱动全篇结论的 y 轴利用率是比值，同样不变。变的只是绝对数值与生物学身份。
- **标签中性化。** 通路/基因/分组名被机械替换为中性 token（`Signature A–D`、`set-A–D`、`Condition (within-subject)`、`S01–S07`）。样本登录号改为 `S01–S07`。
- **脚本逻辑一字未改。** 12 份模型提交是模型逐字的绘图逻辑，**只替换了领域识别性字符串字面量**。审计报告的每一个渲染缺陷（坐标轴压平、占位符未替换、缺端点标记）都在绘图逻辑里、不在标签里，所以全部缺陷在脱敏数据上原样复现。
- **不含任何原图或原始数值。** 已交付的参考图与真实逐样本数值**不在**本仓库。`GOLD/REFERENCE_deidentified.*` 是从脱敏数据重新生成的。

中性 token 与真实领域的映射不予公开，因此无法从本仓库还原真实身份。

**为什么这对文章重要：** 关键在于——本评测**脱胎于真实、被 PI 认可的实际使用**，而非人为造的玩具；这正是它揭示的失效模式值得报告的原因。脱敏在保护未发表工作的同时保留了这一 provenance。
