# llm-figure-eval-postmortem

*中文版 → [README.zh.md](README.zh.md)*

A methodology post-mortem of a small LLM figure-generation benchmark.

**One-line finding:**
Trying to benchmark 4 models on a real figure task, the actual result was a **failure mode of my own evaluation method** — an LLM judge and the tested models share the same blind spot (neither can see the rendered figure), so the rubric was calibrated on the wrong dimensions and rated 3/4 models near-perfect while an expert would ship only 2/12. An in-memory figure auditor then caught defects both had missed.

Read the write-up: **[BLOG.en.md](BLOG.en.md)** (English) · **[BLOG.md](BLOG.md)** (中文)

---

## What's here

```
├── BLOG.en.md / BLOG.md      the post-mortem (EN / 中)
├── LIMITATIONS.md            full boundary statement (EN / 中) — read before citing anything
├── DEIDENTIFICATION.md       how the real, PI-approved task was de-identified (not random data)
└── eval_package/
    ├── PROMPT.md             the verbatim task given to each model (de-identified)
    ├── RUBRIC.md             v1 pre-registered rubric (kept as-is for provenance)
    ├── README_protocol.md    the fair-run protocol
    ├── SCORES_first_pass.md  the first-pass human scoring (some conclusions later overturned)
    ├── INPUT/                the frozen input the models see (de-identified)
    ├── GOLD/                 answer key derived from INPUT + a de-identified reference figure
    ├── scripts_and_figures/  12 submissions: script + same-named figure (png/pdf)
    └── AUDIT/
        ├── fig_audit.py                     the in-memory figure auditor
        ├── AUDIT_findings_and_RUBRIC_v2.md  results, corrections, and the revised rubric
        └── raw_metrics/                     12 machine-measured metric JSONs
```

## Reproduce the audit

```bash
export INPUT_DIR="$PWD/eval_package/INPUT"
python3 eval_package/AUDIT/fig_audit.py \
        eval_package/scripts_and_figures/deepseek_python_20260717_8e3482.py out.json
cat out.json    # y_util_per_panel, n_text_overlaps, literal_placeholders, ...
```
Requires `numpy pandas matplotlib scipy`. Audit numbers trace to `eval_package/AUDIT/raw_metrics/*.json`; the answer key to `eval_package/GOLD/ANSWER_KEY_from_INPUT.csv`; the first-pass human scores to `eval_package/SCORES_first_pass.md`. The upstream scorecard corpus (the "46 problem points / 70%") is a private work record — only its summary is cited (see [LIMITATIONS.md](LIMITATIONS.md)).

## Boundaries

Single task, single (non-blind) judge, small-n → **exploratory, not confirmatory**; no "model A beats model B." All statements about the web-only model are **harness** statements ("one-shot under a no-execution config"), not model-capability claims. See **[LIMITATIONS.md](LIMITATIONS.md)** in full before drawing any conclusion.

## License

Code (incl. `fig_audit.py`) under MIT; prose and figures under CC BY 4.0. See [LICENSE](LICENSE).
