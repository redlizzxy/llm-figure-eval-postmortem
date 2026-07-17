# Limitations / 局限声明

Read this before drawing any conclusion from this repository.
在从本仓库得出任何结论前，请先读本文件。

---

## English

1. **Generation-time harness is not equalized — the key confound.**
   GPT-5.6 ran via Codex and Claude Opus 4.8 in VS Code; both can execute, self-check, and iterate before submitting. DeepSeek ran via the official web UI, with **no execution environment — one-shot, blind**. The protocol's "deliverable = self-contained script, evaluator runs it uniformly" removed only the **execution-time** harness gap, not the **generation-time** one. DeepSeek's defects (an unsubstituted placeholder, axis flattening) are exactly the "you'd catch it if you ran it once" kind. Therefore every DeepSeek-related statement is confined to **"one-shot output under a no-execution web config is unreliable"** and is **not** a model-capability claim.

2. **As-accessible, not model-capability.**
   DeepSeek's expert mode could not accept file uploads, and the ChatGPT account used was the free tier. This is an evaluation under the configurations I could actually reach, not under each model's best-case setup.

3. **Evaluator self-conflict, non-blind.**
   The LLM judge in the first pass is itself a Claude model, and the field under test includes a Claude Opus 4.8 submission. Scoring was not blind. This is itself one of the article's findings, not a footnote — and it is why the revised protocol routes visual quality to expert blind-pairwise.

4. **Data-version drift.**
   The delivered reference figure came from an earlier, fuller analysis-pipeline snapshot; the frozen `INPUT/` is a different snapshot, so a per-panel count differs between them. This is **not "the model is right and the reference is wrong"** — it is two snapshots. The answer key can only be derived from the `INPUT` the models actually see.

5. **Single task, single judge, small-n.**
   One task, 12 submissions, one expert reviewer. Conclusions are **exploratory, not confirmatory**. No claim of the form "model A significantly outperforms model B" is made or supported. To strengthen: more tasks, multiple reviewers (report inter-rater agreement), more samples per model.

6. **The rubric miscalibration is a result, not a caveat.**
   Three of ten rubric items had zero discrimination on this task, and the one dimension that actually separated models was not a standalone item. This is reported as a finding; do not read the "clean" objective checks as evidence the models are equivalent.

7. **De-identification.**
   All data and labels are de-identified from a real, PI-approved task via a fixed affine transform + neutral relabeling (see [DEIDENTIFICATION.md](DEIDENTIFICATION.md)). Paired-t p-values and `n_up` are exactly preserved; absolute values and domain identity are not the originals. No original figure or raw value is shipped.

8. **Reproducibility is not uniform across the numbers.**
   The audit numbers (y-utilization, discrimination) are reproducible via `AUDIT/fig_audit.py`. The first-pass human scores are recorded in `SCORES_first_pass.md`, but subjective judgments are not independently reproducible. The upstream scorecard corpus (the "6 cards / 46 problem points / 70%") is a private work record and is **not** shipped here — the article cites only its summary conclusions. Treat those upstream figures as author-reported, not verifiable from this repository.

---

## 中文

1. **生成期测试框架未平权——关键混杂。**
   GPT-5.6 走 Codex、Claude Opus 4.8 在 VS Code，两者提交前均可执行、自查、迭代；DeepSeek 走官网网页，**无执行环境——一次成型、盲写**。协议里"交付物=自包含脚本、评测者统一执行"只消除了**执行期**测试框架差异，未消除**生成期**差异。DeepSeek 的缺陷（占位符未替换、坐标轴压平）恰是"跑一次就会发现"的类型。因此所有 DeepSeek 相关表述一律限定为**"无执行环境网页配置下一次成型不可靠"**，**非**模型能力断言。

2. **as-accessible，非模型能力评测。**
   DeepSeek 专家模式无法上传文件，所用 ChatGPT 账号为免费版。本评测是在我实际可及的配置下进行的，不代表各模型的最佳配置。

3. **评分者自评冲突、非盲。**
   第一版的 LLM 裁判本身是 Claude 模型，而参赛含一份 Claude Opus 4.8 提交，打分非盲。这本身是本文的**结论之一**，不是脚注——也正因此，修订协议把视觉质量改为用户去名盲配对。

4. **数据版本漂移。**
   已交付的参考图来自更早、更完整的分析管线快照；冻结的 `INPUT/` 是另一个快照，因此某个逐面板计数两者不同。这**不是"模型对、参考图错"**，而是两个快照。答案钥匙只能由模型可见的 `INPUT` 推出。

5. **单任务、单评分者、small-n。**
   一个任务、12 份提交、一位用户复核。结论是**探索性的、非确证性的**。不作也不支持"模型 A 显著优于模型 B"这类断言。增强方向：多任务、多评分者（报告一致性）、每模型更多采样。

6. **rubric 校准错误是结论，不是免责声明。**
   10 项 rubric 中 3 项在本任务零区分度，而真正区分模型的维度不是独立项。这是作为发现报告的；不要把"干净"的客观项读成模型等价的证据。

7. **脱敏。**
   所有数据与标签均从一个真实、被 PI 认可的任务脱敏而来，用固定仿射变换 + 中性改名（见 [DEIDENTIFICATION.md](DEIDENTIFICATION.md)）。配对 t 的 p 值与 `n_up` 完全保留；绝对数值与领域身份非原值。不含任何原图或原始数值。

8. **各数字的可复现程度不一。**
   审计数字（y 利用率、区分度）可用 `AUDIT/fig_audit.py` 复现。第一版人工评分记录在 `SCORES_first_pass.md`，但主观判断无法独立复现。上游评分卡库（“6 张卡 / 46 个问题点 / 70%”）属私有工作记录，**不**随仓发布——文中仅引用其汇总结论。请把这些上游数字视为作者自述，无法从本仓库验证。
