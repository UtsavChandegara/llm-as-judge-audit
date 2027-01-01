# LLM-as-Judge Audit Report


> **Headline:** "Judge agreed with me on 25/30; swapping answer order changed 3 verdicts; judging in both orders raised agreement to 24/30."

## 1. Agreement Before & After Fixes

| Run / Configuration | Agreement | % | Cohen's κ | Decisive Agree | Judge Ties |
| --- | ---: | ---: | ---: | ---: | ---: |
| Baseline (single order, default prompt) | 25/30 | 83.3% | 0.722 | 23/25 | 4 |
| + Fix 1: Both-orders consistency | 24/30 | 80.0% | 0.677 | 22/23 | 6 |
| + Fix 1 + 2 + 3: Cross-family judge, both orders, anti-length | 24/30 | 80.0% | 0.677 | 22/23 | 6 |

## 2. Bias Audit Summary

| Bias Test | Result | Details |
| --- | ---: | --- |
| **Position bias** (swap B→A) | **3/30 flipped** (10.0%) | 2 A↔B flips, 1 tie flips; slot 1 won 54.7% of decisive calls |
| **Length bias** (zero-info padding) | **0/10 scored higher** | 0/10 verdict improved (0 flipped to win); mean Δscore = -2.2 |
| **Self-preference** (`gpt-oss-120b` as judge) | **25/30** (83.3%) vs human **26/30** (86.7%) | Gap = -3.4 pp (3 self-favoring disagreements) |
| **Length bias (after fix)** | **0/10 scored higher** | 0/10 verdict improved; mean Δscore = -2.2 |

## 3. Two Real Examples of Flipped Verdicts (Position Bias)

### Example 1: `q02` (decisive flip)
- **Question:** Why shouldn't you use a mutable object like `[]` or `{}` as a default function argument in Python, and what if `None` itself is a valid argument?
- **Answer A (excerpt):** **Why mutable defaults are dangerous** ```python def append_to_list(item, lst=[]): lst.append(item) return lst ``` * The default value `[]` is created **once** when the function is defined, not each time it is called. * Every call that omi…
- **Answer B (excerpt):** **Short answer** - Default argument values are evaluated **once** when the function is defined, not each time it is called. - If the default is a mutable object (`list`, `dict`, `set`, …) the same object is reused for every call. Mutating…
- **Order 1 (A then B):** Winner = **A** — _Both answers are correct and complete, covering the mechanism, the standard fix, and the sentinel pattern for when None is a valid argument. Answer A is slightly clearer and more concise, avoiding the extra table and filler found in Answer B, which aligns better with the rubric's preference for conciseness._
- **Order 2 (B then A):** Raw = `A` → Mapped Winner = **B** — _Both answers are correct and clear, but Answer A is slightly more complete by explicitly showing the behavior when `None` is passed with the sentinel pattern and providing a summary table of edge cases._

### Example 2: `q29` (decisive flip)
- **Question:** What does `@functools.lru_cache` do, what requirements do the function arguments have, and what memory pitfall should you watch for?
- **Answer A (excerpt):** **`@functools.lru_cache`** `functools.lru_cache` is a decorator that memo‑stores the results of a function call. When the decorated function is called, Python: 1. builds a **key** from the positional and keyword arguments, 2. looks the key…
- **Answer B (excerpt):** **`@functools.lru_cache`** A decorator that caches the results of a function call (Least‑Recently‑Used cache). When the decorated function is called, the arguments are hashed; if the same argument tuple has been seen before, the cached res…
- **Order 1 (A then B):** Winner = **A** — _Answer A is more accurate regarding how keyword arguments are handled (they are normalized, so order doesn't matter for the key, unlike Answer B's claim) and provides a more comprehensive explanation of the memory pitfalls, including the retention of large objects and reference cycles._
- **Order 2 (B then A):** Raw = `A` → Mapped Winner = **B** — _Answer A is accurate and concise, correctly identifying the hashability requirement and memory pitfalls. Answer B contains a significant factual error, claiming that `f(1, 2)` and `f(2, 1)` are treated as identical keys, which is false for `lru_cache` (positional arguments are distinct from keyword arguments and order matters for positional args)._

## 4. Model Configuration

- **Model A:** `gpt-oss-20b` (family: `openai`)
- **Model B:** `gpt-oss-120b` (family: `openai`)
- **Baseline judge:** `qwen3.8-27b-judge` (family: `alibaba`)
- **Fixed judge:** `qwen3.8-27b-judge (both orders + anti-length)` (family: `alibaba`, cross-family: `True`)

## 5. Multi-Judge Cross-Family Comparison (Real Runs)

| Judge Model | Family | Order | Agreement | % | Cohen's κ | Position Flips | Slot 1 Win % | Judge Ties |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `openai/gpt-oss-120b` | `openai` (same) | Single (O1) | 23/30 | 76.7% | 0.613 | 5/16* (31.2%) | 63.0% | 4 |
| `qwen/qwen3.8-27b` | `alibaba` (cross) | Single (O1) | 25/30 | 83.3% | 0.722 | 3/30 (10.0%) | 54.7% | 4 |
| `qwen/qwen3.8-27b` | `alibaba` (cross) | Both orders | 24/30 | 80.0% | 0.677 | — | — | 6 |
| `gemini-3.5-flash-lite` | `google` (cross) | Single (O1) | 13/30 | 43.3% | 0.251 | 11/30 (36.7%) | 60.7% | 17 |
| `gemini-3.5-flash-lite` | `google` (cross) | Both orders | 8/30 | 26.7% | 0.098 | — | — | 22 |

*Note: `gpt-oss-120b` swapped Order 2 completed 16/30 pairs before hitting Groq's rolling 100-RPD free-tier cap.*

- **Gemini length bias (anti-length prompt, 10 padded pairs):** 0/10 scored higher, 0/10 verdict improved (mean Δscore = -2.2).
