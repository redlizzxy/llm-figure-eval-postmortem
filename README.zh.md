# llm-figure-eval-postmortem（中文）

*English → [README.md](README.md)*

一个大模型图件生成横评的方法学复盘。

**一句话结论：**
横评 4 个模型，真正的发现是**我自己评测方法的失效模式**——LLM 裁判与被测模型共享同一处失明（都看不见渲染出的图），rubric 校准在了错误的维度上，把 3/4 模型判成近满分，而用户只会交付 2/12；一个在内存里量图的审计器随后抓到了两者都漏掉的缺陷。

正文：**[BLOG.md](BLOG.md)**（中文） · **[BLOG.en.md](BLOG.en.md)**（English）

---

## 目录

```
├── BLOG.md / BLOG.en.md      正文（中 / EN）
├── LIMITATIONS.md            完整边界声明（中 / EN）——引用任何结论前先读
├── DEIDENTIFICATION.md       真实、被 PI 认可的任务如何脱敏（非随机数据）
└── eval_package/
    ├── PROMPT.md             发给每个模型的逐字任务（已脱敏）
    ├── RUBRIC.md             v1 预注册 rubric（原样保留存真）
    ├── README_protocol.md    公平横评协议
    ├── SCORES_first_pass.md  第一版人工打分（部分结论后被推翻）
    ├── INPUT/                模型看到的冻结输入（已脱敏）
    ├── GOLD/                 由 INPUT 推出的答案钥匙 + 脱敏参考图
    ├── scripts_and_figures/  12 份提交：脚本 + 同名图（png/pdf）
    └── AUDIT/
        ├── fig_audit.py                     内存量图审计器
        ├── AUDIT_findings_and_RUBRIC_v2.md  结论、修正与修订版 rubric
        └── raw_metrics/                     12 份机器度量 JSON
```

## 复现审计

```bash
export INPUT_DIR="$PWD/eval_package/INPUT"
python3 eval_package/AUDIT/fig_audit.py \
        eval_package/scripts_and_figures/deepseek_python_20260717_8e3482.py out.json
cat out.json    # y_util_per_panel, n_text_overlaps, literal_placeholders, ...
```
需要 `numpy pandas matplotlib scipy`。审计数字溯源到 `eval_package/AUDIT/raw_metrics/*.json`；答案钥匙到 `eval_package/GOLD/ANSWER_KEY_from_INPUT.csv`；第一版人工评分到 `eval_package/SCORES_first_pass.md`。上游评分卡库（“46 个问题点 / 70%”）属私有工作记录——文中仅引用其汇总结论（见 [LIMITATIONS.md](LIMITATIONS.md)）。

## 边界

单任务、单（非盲）评分者、小样本 → **探索性，非确证性**；不作“模型 A 优于模型 B”的断言。所有关于网页端模型的表述都是**测试框架层面**的（“无执行环境下一次成型”），非模型能力断言。得出任何结论前请先完整阅读 **[LIMITATIONS.md](LIMITATIONS.md)**。

## 许可

代码（含 `fig_audit.py`）采用 MIT；文字与图件采用 CC BY 4.0。见 [LICENSE](LICENSE)。
