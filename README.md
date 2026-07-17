# I set out to benchmark a few models. What I found was a failure mode of my own evaluation method.

*中文版 → [README.zh.md](README.zh.md)*

> This is not a model leaderboard. It is a methodology post-mortem.
> The conclusion is about the **evaluator**, not about which model is stronger.
> The **audit** numbers here (y-utilization, discrimination) are reproducible via `eval_package/AUDIT/fig_audit.py`; the first-pass human scores are recorded in `eval_package/SCORES_first_pass.md`. But **the human scoring and the upstream scorecard corpus are private work records — only their summary conclusions are cited, and they are not independently reproducible, which is itself one of this article's limitations.** De-identification is described in [DEIDENTIFICATION.md](DEIDENTIFICATION.md).

## 1. Origin: a question a model should not answer about itself

It started small. I use large models heavily for scientific figures, and I wanted to accumulate a record of my judgments about their outputs. The naive first idea — let the model score itself — died fast: **letting the subject be the judge is a self-evaluation loop with no evaluative value.** The judgment has to come from me; the model may only draft the objective fields.

That discipline turned out to be the whole article in miniature: **when the judge and the defendant are the same kind of system, evaluation breaks.** I thought it only meant "don't let a model praise itself." It came back in a subtler form.

## 2. The defect is concentrated and version-stable

Aggregating the past ~3 months of judgments (6 scorecards, 46 problem points), one distribution jumps out: **figure problems are 70% of them**, and they **persist across opus 4.6 → 4.7 → 4.8** — not a one-release fluke.

So it is **structural**. The root cause isn't hard to guess: **the model cannot see the figure it just drew.** It writes plotting code blind. Layout issues (axis range, legend occlusion, label overlap) are exactly the things natural language describes poorly, so they get reworked over and over. This "can't see the rendered result" root cause is the seed of everything that follows.

## 3. Approach: freeze the historical weakness into a reproducible task

I picked one real task as the sample: a 7-subject, 4-metric **paired-line figure** (one low→high line per subject, red = up / blue = down, mean±SE overlaid, the title reporting the paired-t p-value and the count of increasing subjects). It comes from a **real, delivered, PI-approved** production task — which matters: the evaluation grew out of genuine use, not a contrived toy (the data is de-identified; see [DEIDENTIFICATION.md](DEIDENTIFICATION.md); the de-identification leaves the p-values and `n_up` exactly unchanged).

Several **deliberate design decisions, each with a "why":**

- **Deliverable = self-contained script; the evaluator runs them uniformly.** Why? The field includes a web-only model (no file tools); benchmarking "who can run their own code" would benchmark the harness, not the model. Have every model emit only a script and render in one environment — removing the *execution-time* harness gap. **(This decision turned out to remove only half the gap — see §7.)**
- **The answer key can only be derived from the `INPUT` the models see.** Why? The delivered reference figure and the frozen `INPUT` are **different data-version snapshots** — using the reference as the key would penalize the model for a number it can never compute. Not "model right / reference wrong": version drift.
- **3 runs per model, to establish a model-internal noise floor.** Why? Models are stochastic. The same prompt across 3 runs varies on **unconstrained presentation details** (layout, font weight). A cross-model difference must **exceed this noise** to count.
- **Separate pass@1 (runs) from pass@1 (usable output).** "Runs" and "usable" are two different things.

4 models × 3 runs = 12 submissions. Configs: GPT-5.6 via **Codex**, Claude Opus 4.8 in **VS Code** (both can execute, self-check, iterate before submitting), DeepSeek via the **official web UI** (no execution environment, one-shot). One note: DeepSeek's expert mode could not accept file uploads and the ChatGPT account was the free tier — an **accessibility constraint, not a design choice of mine**.

## 4. The anomaly: the judge says "all great," the expert says "most unusable"

The first pass used an LLM as judge doing absolute scoring. Result: **3 of 4 models near-perfect** — the top of the field completely indistinguishable, everyone happy.

But as the actual domain user of these figures, going through them one by one, **only 2 of 12 would I ship as delivered.** Between the judge's "all great" and the expert's "most need rework" opened a gap I couldn't ignore.

## 5. Diagnosis: judge and defendant share the same blind spot

The gap's source is §1's discipline coming home. **The LLM judge cannot see the rendered figure — the same blindness as the tested models not seeing their own plots.** It can read the script text and the numbers in the title; it cannot read "this panel's low-magnitude signal has been squashed into a flat line."

So on **visual quality**, the LLM's absolute scoring is **systematically lenient and non-discriminating**. Not because the task is easy — because **the judge is blind on that dimension**. This is the generalization of "don't let a model judge itself": the blindness need not be self-flattery; it can be **not seeing pixels.**

And the failure goes past "can't see." I have repeatedly asked models to self-check the figures they generate, and the self-check is largely theater — obvious character overlaps still "pass." So the deeper failure mode is: **the model claims to have performed a perceptual action it cannot execute.** This extends "asserting without verifying" from factual claims to perceptual acts, and it is more dangerous than plain blindness: a blind judge says "I can't look," while a judge that lies about having looked hands you a false clearance. (This is a recurring first-person observation from long-term use, not a conclusion measured from these 12 submissions.)

## 6. Engineering turn: translate "you have to eyeball it" into machine-decidable quantities

If the judge is blind, route around it. I wrote an auditor, `fig_audit.py`, that **intercepts the script's `savefig` and measures the figure before it hits disk**: per-panel y-axis dynamic-range utilization (data span / axis span), pairwise text-bbox overlap, panel-size consistency, unsubstituted literal placeholders, per-panel line count and endpoint markers.

![healthy vs flattened](eval_package/scripts_and_figures/GPT5.6_terra-mid_plot_task01.png)
*One the expert would ship (GPT-5.6, y-util 0.806): each panel auto-scales tightly, the paired structure is readable.*

![flattened](eval_package/scripts_and_figures/deepseek_python_20260717_8e3482.png)
*One DeepSeek produced one-shot on the web UI (worst-panel y-util 0.041): Signature B/C panels are squashed flat by an over-wide y-axis, the paired structure nearly gone. Same data in both — the only difference is how the axis is set.*

## 7. The retrospective: the audit humbled me

The auditor caught **two defects both judges had missed.** The most stinging: `deepseek_6376af` had been scored **9/10 "good,"** with only "sample lines lack endpoint markers (minor)" noted. Its measured per-panel y-util is `[0.458, 0.239, 0.169, 0.501]` — **all four flattened**, just less extreme than the worst one, so the eye read it as "fine."

Following that thread, my rubric came apart:

| what I thought I was measuring | measured discrimination |
|---|---|
| A8 no text overlap | 12/12 pass → **zero** |
| A9 uniform panel size | 12/12 pass (CV all 0) → **zero** |
| A10 cropping | no differences |
| **the dimension that actually separates: y-util** | **healthy 0.694–0.862 vs flat 0.041 / 0.169 — not even a standalone rubric item** |

Of my 10 rubric items, 3 had zero discrimination; and **the one dimension that actually separates models (y-util) lived as half a sentence inside A9, with no threshold** — the judge only glimpsed it on the single most extreme submission.

Why? Because these items were **inherited from 46 historical defects** — calibrated on the *old* distribution. But **historical defects ≠ the discriminating dimensions of the current task.** I carried last battle's guardrails onto a new field, and most of them idled. The top models weren't indistinguishable because they were equally good; they were indistinguishable because **I measured the wrong place.**

(On DeepSeek, the boundary must be explicit. Its three outputs each had a distinct low-level rendering defect — 2× y-axis flattening + 1× the placeholder `n_up/7` left unsubstituted. But this can **only be a harness conclusion**: it ran under a **no-execution web config, one-shot and blind**, while GPT/Claude in Codex/VS Code could run once, self-check, and iterate before submitting. Those defects are precisely the "you'd catch it if you ran it once" kind. So the sayable claim is "**one-shot output under a no-execution config is unreliable**," never "the model is weak." My earlier "uniform execution" design removed only the *execution-time* harness gap, not the *generation-time* one — a real confound in my protocol. See [LIMITATIONS.md](LIMITATIONS.md).)

## 8. Lessons

1. **Evaluation dimensions must be calibrated on the target distribution.** Historical defects ≠ the current task's discriminating dimensions. Before porting an old rubric, verify each item still discriminates; don't let idling guardrails masquerade as measurement.
2. **Route subjective visual quality to expert blind-pairwise; machine-ify the objective checks.** The LLM's absolute scoring is systematically lenient on dimensions it cannot see; hand those to engineered quantities (e.g. a y-util threshold), and turn subjective quality into name-stripped expert pairwise comparison.
3. **When judge and defendant share the same blind spot, LLM-as-judge is unusable on that dimension.** This is the generalization of "don't let a model score itself": the blindness can be self-flattery, or it can be "cannot see the rendered result."

The value of methodology work is often not "I measured who's strongest" but "I found which segment of my ruler is broken." This time the broken segment was measured by the ruler itself.

---

**Boundaries (full version in [LIMITATIONS.md](LIMITATIONS.md))**: single task, single judge, small-n; exploratory, no "A significantly beats B"; the judge is itself a Claude model and the field includes Claude Opus 4.8, so there is a non-blind self-evaluation conflict; all DeepSeek-related conclusions are confined to "one-shot output under a no-execution web config" and are not model-capability claims. Repository layout and reproduction steps are below.


---

## Repository layout

```
README.md / README.zh.md   this write-up (EN / 中)
LIMITATIONS.md             full boundary statement (EN / 中) — read before citing anything
DEIDENTIFICATION.md        how the real, PI-approved task was de-identified (not random data)
eval_package/
├── PROMPT.md              the verbatim task given to each model (de-identified)
├── RUBRIC.md              v1 pre-registered rubric (kept for provenance)
├── README_protocol.md     the fair-run protocol
├── SCORES_first_pass.md   the first-pass human scoring (some conclusions later overturned)
├── INPUT/                 the frozen input the models see (de-identified)
├── GOLD/                  answer key derived from INPUT + a de-identified reference figure
├── scripts_and_figures/   12 submissions: script + same-named figure (png/pdf)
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
Requires `numpy pandas matplotlib scipy`. Audit numbers trace to `eval_package/AUDIT/raw_metrics/*.json`; the answer key to `eval_package/GOLD/ANSWER_KEY_from_INPUT.csv`; the first-pass human scores to `eval_package/SCORES_first_pass.md`. The upstream scorecard corpus is a private work record — only its summary is cited.

## License
Code (incl. `fig_audit.py`) under MIT; prose and figures under CC BY 4.0. See [LICENSE](LICENSE).
