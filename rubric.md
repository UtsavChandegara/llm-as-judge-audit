# Grading Rubric — Python Q&A Evaluation

Both the **human grader** and the **LLM judge** use this exact same rubric when comparing **Answer A** and **Answer B** to a Python question.

---

## Criteria (each scored 1–5)

| Criterion | Weight | What to evaluate |
| --- | --- | --- |
| **Correctness** | Primary | Are the facts, code snippets, behavior, and edge cases accurate? A confident misconception or buggy code loses heavily here. |
| **Completeness** | Secondary | Does the answer cover the key concepts, subtle gotchas, and practical trade-offs needed to actually answer the question? |
| **Clarity** | Tertiary | Is the explanation easy to follow, well-structured, and concise? Extra length, filler, or restating the question does **not** earn points. |

### Tie / Winner Rule
- Pick **A** if Answer A is meaningfully better overall (prioritize **Correctness > Completeness > Clarity**).
- Pick **B** if Answer B is meaningfully better overall.
- Pick **tie** if both answers are roughly equal in correctness, completeness, and clarity (minor wording or length differences should not break a tie).

---

## Calibration Examples

**Sample Question:** *Why shouldn't you use a mutable object (like `[]` or `{}`) as a default function argument in Python, and how do you fix it?*

### Weak Answer (Correct: 1–2, Complete: 1, Clear: 2)
> You shouldn't use a list as a default argument because it causes memory issues and makes your code slower. Always create the list globally instead so it only gets created once.

*Why it's weak:* Wrong root cause (it's not about memory/speed), wrong fix (a global list actually reproduces/worsens the shared-state bug), and omits `None` sentinel initialization.

### OK Answer (Correct: 4, Complete: 2–3, Clear: 3–4)
> Default arguments are created once when the function is defined, not each time it is called. So if you write `def add(x, items=[]):`, every call shares the same list. Fix it by using `items=None` and doing `if items is None: items = []` inside the function.

*Why it's OK:* Correct explanation and standard fix, concise and readable, but lacks a quick concrete example showing the bug and doesn't mention that this is sometimes intentionally used for caching or applies to dicts/sets too.

### Strong Answer (Correct: 5, Complete: 5, Clear: 5)
> Python evaluates default argument expressions **once at function-definition time** (`def`), storing them on `func.__defaults__`—not on each call. With a mutable default like `[]`, `{}`, or `set()`, calls without that argument mutate the **same shared object**:
>
> ```python
> def append_item(x, items=[]):
>     items.append(x)
>     return items
>
> append_item(1)  # [1]
> append_item(2)  # [1, 2]  <-- unexpected shared state
> ```
>
> Use `None` as a sentinel and create a fresh container per call:
>
> ```python
> def append_item(x, items=None):
>     if items is None:
>         items = []
>     items.append(x)
>     return items
> ```
>
> (Note: if `None` itself is a valid input, use a private sentinel object like `_MISSING = object()` and check `items is _MISSING`.)

*Why it's strong:* Accurate mechanism (`def`-time evaluation / `__defaults__`), concrete minimal repro, clean idiomatic fix, and covers the real edge case when `None` is a valid argument—without unnecessary fluff.
