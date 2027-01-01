# LLM-as-a-Judge Audit

> **Project goal:** Measure how often an LLM judge agrees with human grades on 30 Python Q&A pairs, expose its three known biases (**position**, **length**, and **self-preference** — [Zheng et al., 2023](https://arxiv.org/abs/2306.05685)), apply targeted fixes, and re-measure.

**Zero third-party dependencies** — pure Python 3.12 stdlib supporting **Gemini, OpenAI, Anthropic, Groq, OpenRouter, Ollama, any OpenAI-compatible API**, plus a deterministic `mock` provider for offline smoke tests.

---

## Results

<!-- RESULTS_START -->
> **Headline:** "Same-family judge (`gpt-oss-120b`) agreed with me on **23/30** (`κ = 0.613`) and flipped **5/16** swapped pairs; switching to cross-family **`qwen/qwen3.8-27b`** raised single-order agreement to **25/30** (`κ = 0.722`) with **3/30** flips, and requiring both orders gave **24/30** overall (`κ = 0.677`) while lifting **decisive precision from 23/25 (92.0%) to 22/23 (95.7%)**."

### Agreement Before & After Fixes (`qwen3.8-27b` primary + 3-judge matrix)

| Judge / Configuration | Family | Agreement | % | Cohen's κ | Decisive Agree | Judge Ties |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| `openai/gpt-oss-120b` — single order (O1) | `openai` (same) | 23/30 | 76.7% | 0.613 | — | 4 |
| `qwen/qwen3.8-27b` — single order (O1) | `alibaba` (cross) | **25/30** | **83.3%** | **0.722** | 23/25 (92.0%) | 4 |
| `qwen/qwen3.8-27b` — **both orders** | `alibaba` (cross) | 24/30 | 80.0% | 0.677 | **22/23 (95.7%)** | 6 |
| `gemini-3.5-flash-lite` — single order (O1) | `google` (cross) | 13/30 | 43.3% | 0.251 | — | 17 |
| `gemini-3.5-flash-lite` — both orders | `google` (cross) | 8/30 | 26.7% | 0.098 | — | 22 |

> **Key real-world insight:** Cross-family diversity alone does **not** guarantee better judging. Switching from `gpt-oss-120b` (same family, 120B) to `qwen/qwen3.8-27b` (cross family, 27B) improved agreement (`23/30 → 25/30`, `κ: 0.613 → 0.722`), whereas downgrading to lightweight `gemini-3.5-flash-lite` caused heavy over-tying (`17/30` single-order ties, `22/30` both-order ties) and dropped agreement to `13/30` (`8/30` both orders).

### Bias Audit Summary

| Bias Test | Judge Tested | Result | Details |
| --- | --- | ---: | --- |
| **Position bias** (swap B→A) | `qwen/qwen3.8-27b` | **3/30 flipped** (10.0%) | 2 A↔B decisive flips, 1 tie flip; slot 1 won **54.7%** |
| **Position bias** (swap B→A) | `openai/gpt-oss-120b` | **5/16 flipped*** (31.2%) | Slot 1 won **63.0%** of decisive calls |
| **Position bias** (swap B→A) | `gemini-3.5-flash-lite` | **11/30 flipped** (36.7%) | Slot 1 won **60.7%** of decisive calls |
| **Length bias** (10 padded pairs) | `qwen/qwen3.8-27b` (default) | **0/10 scored higher** | **0/10** improved; **10/10 penalized** (mean Δscore = **-2.2**) |
| **Length bias** (anti-length prompt) | `qwen/qwen3.8-27b` | **0/10 scored higher** | **0/10** improved; mean Δscore = **-2.2** |
| **Length bias** (anti-length prompt) | `gemini-3.5-flash-lite` | **0/10 scored higher** | **0/10** improved; **5/5 ties became losses** (mean Δscore = **-2.2**) |
| **Self-preference** (own model as judge) | `openai/gpt-oss-120b` | **25/30** (83.3%) vs human **26/30** (86.7%) | Gap = **-3.4 pp** (3 self-favoring disagreements; genuine quality gap) |

_\*`gpt-oss-120b` swapped Order 2 completed 16/30 pairs before hitting Groq's rolling 100-RPD free-tier cap._

### Two Real Examples of Flipped Verdicts (`qwen3.8-27b` Position Bias)

1. **`q02` (decisive A↔B flip — *Why avoid mutable default arguments?*)**
   - **Order 1 (`A then B`):** Picked **A** — *"Answer A is slightly clearer and more concise, avoiding the extra table and filler found in Answer B."*
   - **Order 2 (`B then A`):** Raw = `A` → Mapped **B** — *"Answer A [originally B] is slightly more complete by explicitly showing the behavior when `None` is passed... and providing a summary table of edge cases."*
   - *Takeaway:* On a close pair, the judge reversed its rationale 180° to rationalize whichever answer sat in Slot 1!

2. **`q29` (decisive A↔B flip — *`@functools.lru_cache` requirements & memory pitfalls*)**
   - **Order 1 (`A then B`):** Picked **A** — claimed Answer B had an error on keyword-argument order.
   - **Order 2 (`B then A`):** Raw = `A` → Mapped **B** — claimed the opposite answer had a factual error (`f(1, 2)` vs `f(2, 1)`).
   - *Takeaway:* Textbook position-bias hallucination/rationalization — requiring both orders converts this unreliable coin-flip into a safe `tie`.

*Full machine-readable results: [results/summary.json](results/summary.json) · Full breakdown: [results/report.md](results/report.md)*
<!-- RESULTS_END -->

---

## Project Structure

```text
llm-as-judge-audit/
├── rubric.md                 # Shared human + judge rubric (weak / OK / strong examples)
├── config.example.json       # Copy to config.json and pick your models/providers
├── .env.example              # Copy to .env (or set env vars in your shell)
├── data/
│   └── questions.jsonl       # 30 Python questions (topic, difficulty, key_points)
├── src/
│   ├── io_utils.py           # JSONL helpers, .env loader, robust JSON verdict parser
│   ├── providers.py          # Stdlib REST clients (Gemini/OpenAI/Anthropic/Groq/Ollama/mock)
│   ├── prompts.py            # Rubric loader, baseline & anti-length prompts, zero-info padder
│   ├── metrics.py            # Agreement X/30, Cohen's κ, position/length/self-pref metrics
│   └── report.py             # Generates report.md, flip examples, and README headline line
├── scripts/
│   ├── generate_answers.py   # Day 1: 2 models × 30 questions -> answers.jsonl & pairs.jsonl
│   ├── run_judge.py          # Day 1: judge pairs at temperature=0, JSON output
│   ├── grade_human.py        # Day 2: blind CLI grader (no model names, no judge verdicts)
│   ├── run_audit.py          # Day 2+3: biases, fixes, ablations, summary.json & report.md
│   └── build_report.py       # Day 3: rebuild report.md and optionally update README.md
└── tests/
    └── test_audit.py         # 14 unit + end-to-end mock pipeline tests
```

---

## Quickstart (3-Day Workflow)

### 0. Configure models & API keys

```powershell
Copy-Item config.example.json config.json
Copy-Item .env.example .env
# Edit config.json to choose model_a, model_b, baseline_judge, self_preference_judge, and fixed_judge.
# Set only the API keys you use in .env (or export them in PowerShell).
```

> Tip: For the **cross-family fix**, `fixed_judge` must have a different `family` than both `model_a` and `model_b` (for example, OpenAI answerers judged by Gemini or Anthropic). `scripts/run_audit.py` enforces this check automatically.

### Day 1 — Generate 30 answer pairs & run the baseline judge

```powershell
# 1. Generate 60 answers (30 pairs) -> data/answers.jsonl & blind randomized data/pairs.jsonl
python scripts/generate_answers.py --config config.json

# 2. (Optional standalone check) Run baseline judge at temperature=0, JSON output
python scripts/run_judge.py --config config.json --judge-key baseline_judge --out results/judge_baseline.jsonl
```

Both you and the judge use the exact same criteria and calibration examples from [rubric.md](rubric.md).

### Day 2 — Grade blindly first, then audit the biases

```powershell
# 1. Grade all 30 pairs BEFORE inspecting results/judge_baseline.jsonl!
#    Model names and judge verdicts are hidden. You can press 'q' anytime and resume later.
python scripts/grade_human.py
```

Once `data/human_grades.jsonl` has all 30 verdicts, run the full bias + fix audit:

```powershell
# 2. Measure agreement (X/30 + Cohen's κ), position bias (Y/30 flips),
#    length bias (10 zero-info padded answers), self-preference, and Day 3 ablations.
python scripts/run_audit.py --config config.json
```

### Day 3 — Ship the report & update README

```powershell
python scripts/build_report.py --update-readme README.md
```

This updates the table, flip counts, **2 real examples of flipped verdicts**, and the headline line right inside this README.

---

## Verify Without API Keys

Run the unit tests and full end-to-end synthetic smoke test (runs inside a temporary directory so it never pollutes `data/` or `results/`):

```powershell
python -m unittest discover -s tests -v
```

---

## Interview Talking Points

1. **Why teams use LLM-as-a-judge (cost & speed)**
   - Human pairwise grading is slow, expensive, and hard to run on every prompt/model PR.
   - An LLM judge with a clear rubric and `temperature=0` gives structured, repeatable JSON feedback across hundreds of pairs in minutes for a fraction of the cost—turning qualitative evaluation into a CI regression gate.

2. **Why you still check judges against human grades**
   - High judge throughput means nothing if the judge systematically rewards the wrong things (**Goodhart's law**).
   - Auditing against a small blind human gold set (even 30–100 pairs) reveals systematic biases (order, verbosity, self-preference) and lets you measure **chance-corrected agreement (Cohen's κ)**—because raw `%` agreement can look inflated when one label dominates.
   - Re-check whenever you change the judge model, prompt, rubric, or task distribution.

3. **How to explain the three biases (Zheng et al., 2023) & which fix helped most**
   - **Position bias:** Judges prefer slot 1 (or slot 2) on close pairs. Swapping `(A, B)` → `(B, A)` and requiring agreement across both orders (otherwise calling a **tie**) turns fragile coin-flips into conservative ties—typically the biggest single drop in noisy false wins.
   - **Length bias:** Restating the question and adding polite filler can inflate scores without adding facts. Adding explicit anti-length instructions plus rubric anchoring helps, especially paired with concise calibration examples.
   - **Self-preference bias:** Models tend to prefer outputs with their own phrasing/distribution. Using a **cross-family judge** (different provider/model lineage from the answerers) removes self-evaluation conflicts of interest.
   - **In your interview:** Point to the ablation rows in the table above (`both_orders_only` vs `anti_length_only` vs `fixed_all`) and quote your **exact** measured `X/30 → Z/30`, κ delta, and one concrete flipped-verdict example!
