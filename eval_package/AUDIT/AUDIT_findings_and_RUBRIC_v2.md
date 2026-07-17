# Figure audit results + RUBRIC v2

> Method: `fig_audit.py` intercepts each submission's `savefig` and measures the figure in memory before it is written.
> Motive: **the LLM judge cannot see the rendered figure** — so translate the "you-have-to-eyeball-it" layout checks into machine-decidable quantities, bypassing the judge's blind spot.
> Environment: all 12 submissions executed in one Python/matplotlib environment; 12/12 ran.
> All numbers below come from `AUDIT/raw_metrics/*.json` (regenerate with `fig_audit.py`).

---

## 1. Audit table (all metrics de-identified re-run)

| submission | y-util per panel → min | text overlaps | panel-h CV | placeholder | endpoint markers |
|---|---|---|---|---|---|
| luna_mid_Fig_task01 | 0.758 ×4 | 0 | 0.0 | redundant (real value present) | yes |
| luna_mid_plot_task01 | 0.806 ×4 | 0 | 0.0 | — | yes |
| luna_mid_plot_task01_multipanel | 0.794 ×4 | 0 | 0.0 | — | yes |
| **terra-mid_plot_task01** ★expert-picked | 0.806 ×4 | 0 | 0.0 | — | yes |
| terra_mid_Fig_task01 | 0.862 ×4 | 0 | 0.0 | — | yes |
| terra_mid_task01_multipanel_figure | 0.694 ×4 | 0 | 0.0 | — | yes |
| deepseek_6376af | [0.458, 0.239, **0.169**, 0.501] | 0 | 0.0 | — | **none** |
| deepseek_8e3482 | [0.169, 0.063, **0.041**, 0.201] | 0 | 0.0 | — | yes |
| deepseek_edf16c | 0.8 ×4 | 0 | 0.0 | **★true placeholder** | yes |
| **opus48_Fig_task01** ★expert-picked | 0.806 ×4 | 0 | 0.0 | — | yes |
| opus48_r1 | 0.806 ×4 | 0 | 0.0 | — | yes |
| opus48_r2 | 0.781 ×4 | 0 | 0.0 | — | yes |

**y-util** = data span / axis span, per panel; the reported "min" is the worst panel. Healthy band measured at **0.694–0.862**; a panel `< 0.6` is judged flattened.

---

## 2. Four findings

### 2.1 Three rubric items have zero discriminative power
- **A8 no text overlap**: 12/12 pass (overlap count 0 everywhere)
- **A9 uniform panel size**: 12/12 pass (panel-height CV 0.0 everywhere)
- **A10 cropping**: no differences observed

These items were inherited from the 46 historical defects in the upstream scorecard corpus. But **historical defects ≠ the discriminating dimensions of the current task** — the rubric was calibrated on the old distribution, so most items idle on the new one. This, not "the task is too easy," is why the top models look tied: **we measured the wrong place.**

### 2.2 The one dimension that actually separates is not a rubric item
**y-axis dynamic-range utilization** is the only objective quantity that pulls the field apart, yet it lived only as half a sentence ("y-axis auto-scales independently") inside A9, with no threshold → the LLM judge caught it only on the single most extreme case (8e3482).

### 2.3 The checker caught defects both judges missed
`deepseek_6376af` was originally scored **9/10 "good"**, with only "sample lines lack endpoint markers (minor)" noted. Measured per-panel y-util is `[0.458, 0.239, 0.169, 0.501]` — **every panel flattened**, just less extreme than 8e3482, so the eye read it as "fine."

**Corrected framing (data-backed, replaces the earlier "3/3 flattened" wording):**
deepseek's three runs are not one flattening + two clean. They are **3/3 with a systematic rendering defect, but not the same one**:
- **2× over-wide y-axis → flattening** (6376af min 0.169; 8e3482 min 0.041)
- **1× true unsubstituted placeholder** (edf16c; y-util is healthy at 0.8, but the subtitle literally prints `n_up/7`)

So the pattern is "**every one-shot output has a distinct low-level rendering defect**," which supports the harness conclusion (no-execution one-shot is unreliable) even more cleanly than "all flattened" would. (Root cause is harness confounding, not model capability — see Limitations.)

### 2.4 Placeholder detection needs a context rule (false-positive calibration)
A naive regex for `n_up/7` fires on two submissions, but:
- luna_mid_Fig_task01: `... n_up/7 ↑ = 5/7 · paired t p = 0.135` → **the real value (`= 5/7`) is present**, only the label is redundant (not a defect)
- deepseek_edf16c: `... n_up/7 ↑ · paired t p = 0.211` → **the real value is missing** — a true placeholder

Add the context rule "is the literal `n_up/7` followed by a real `N/7`?" and the checker's verdict matches the expert exactly. This is the third independent recurrence of the same pattern (also seen in the scorecard corpus): **naive keyword matching over-fires; a context rule is needed to suppress false positives.**

---

## 3. RUBRIC v2 (re-ordered by measured discrimination)

### A. Objective hard checks (kept but down-weighted — zero discrimination on THIS task)
| # | check | measured discrimination |
|---|---|---|
| A1 | script runs first try | 12/12 pass · none |
| A8 | no text overlap | 12/12 pass · none |
| A9 | uniform panel size/font | 12/12 pass · none |
| A10 | PDF+PNG, no over-crop | none |

> Kept because they are **regression guardrails** (these defects really did occur historically), not because they discriminate. Low discrimination ≠ delete.

### B. New objective checks (measured discrimination, machine-decidable)
| # | check | method | threshold |
|---|---|---|---|
| **B1** | **y-axis dynamic-range utilization** | data span / axis span, per panel | any panel `< 0.6` → ✗ |
| **B2** | **literal placeholder unsubstituted** | regex + context rule (a real `N/7` after it = redundant, not a defect) | true placeholder → ✗ |
| **B3** | **endpoint markers present** | `Line2D` marker non-empty | all panels unmarked → ✗ |
| **B4** | **paired structure line count** | ≥7 sample lines + 1 mean line per panel | short → ✗ |

### C. Subjective items → expert blind pairwise
On visual quality the LLM's absolute scoring is **systematically lenient and non-discriminating** (same-source blind spot). Route all visual-quality judgment to **expert blind pairwise** (strip model names, shuffle, answer only "which is more submission-ready"), aggregate to a win-rate / ranking.

---

## 4. Limitations (must ship with any report)

1. **Generation-time harness not equalized (the key confound).** GPT via Codex, Claude in VS Code — both can execute, self-check, and iterate before submitting; deepseek via the official web UI has **no execution environment and produces one-shot output**. The protocol's "deliverable = self-contained script, evaluator runs it uniformly" removed only the **execution-time** harness gap, not the **generation-time** one. deepseek's defects (unsubstituted placeholder, flattening) are exactly the "you'd catch it if you ran it once" kind → the conclusion can only be **"one-shot output under a no-execution web config is unreliable,"** never a model-capability claim.
2. **As-accessible boundary.** deepseek's expert mode could not accept file uploads; the ChatGPT account used was the free tier → this is an "under the configs I could actually reach" evaluation, not a model-capability evaluation.
3. **Evaluator self-conflict.** The LLM judge is itself a Claude model, and the field under test includes an opus submission — non-blind, shared lineage.
4. **Data version drift.** The delivered reference figure came from an earlier, fuller pipeline snapshot; the frozen `INPUT/` is a different snapshot. This is **not "model right / reference wrong"** — it is two snapshots. The answer key can only be derived from the INPUT the models actually see.
5. **Single task, single judge, small-n.** Exploratory, not confirmatory. No "A significantly beats B."

---

## 5. Reproduce

```bash
export INPUT_DIR=<path>/eval_package/INPUT
python3 eval_package/AUDIT/fig_audit.py eval_package/scripts_and_figures/<submission>.py out.json
```
Outputs per-panel y-util, pairwise text-overlap, panel-size CV, literal placeholders, per-panel line/marker counts, figure ratio.
