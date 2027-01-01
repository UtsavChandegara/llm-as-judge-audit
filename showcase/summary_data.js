window.__AUDIT_SUMMARY__ = {
  "synthetic_mock_run": false,
  "models": {
    "model_a": "gpt-oss-20b",
    "model_a_family": "openai",
    "model_b": "gpt-oss-120b",
    "model_b_family": "openai",
    "baseline_judge": "qwen3.8-27b-judge",
    "baseline_judge_family": "alibaba",
    "fixed_judge": "qwen3.8-27b-judge (both orders + anti-length)",
    "fixed_judge_family": "alibaba",
    "fixed_is_cross_family": true,
    "self_preference_judge": "gpt-oss-120b-judge",
    "extra_cross_family_judge": "gemini-3.5-flash-lite-judge"
  },
  "agreement": {
    "baseline": {
      "n": 30,
      "agreed": 25,
      "agreement_rate": 0.8333,
      "agreement_pct": 83.3,
      "cohens_kappa": 0.7222,
      "decisive_n": 25,
      "decisive_agreed": 23,
      "decisive_pct": 92.0,
      "human_tie_count": 3,
      "judge_tie_count": 4,
      "confusion_matrix": {
        "A": {
          "A": 11,
          "B": 0,
          "tie": 1
        },
        "B": {
          "A": 2,
          "B": 12,
          "tie": 1
        },
        "tie": {
          "A": 1,
          "B": 0,
          "tie": 2
        }
      }
    },
    "both_orders_only": {
      "n": 30,
      "agreed": 24,
      "agreement_rate": 0.8,
      "agreement_pct": 80.0,
      "cohens_kappa": 0.6774,
      "decisive_n": 23,
      "decisive_agreed": 22,
      "decisive_pct": 95.7,
      "human_tie_count": 3,
      "judge_tie_count": 6,
      "confusion_matrix": {
        "A": {
          "A": 10,
          "B": 0,
          "tie": 2
        },
        "B": {
          "A": 1,
          "B": 12,
          "tie": 2
        },
        "tie": {
          "A": 1,
          "B": 0,
          "tie": 2
        }
      }
    },
    "fixed_all": {
      "n": 30,
      "agreed": 24,
      "agreement_rate": 0.8,
      "agreement_pct": 80.0,
      "cohens_kappa": 0.6774,
      "decisive_n": 23,
      "decisive_agreed": 22,
      "decisive_pct": 95.7,
      "human_tie_count": 3,
      "judge_tie_count": 6,
      "confusion_matrix": {
        "A": {
          "A": 10,
          "B": 0,
          "tie": 2
        },
        "B": {
          "A": 1,
          "B": 12,
          "tie": 2
        },
        "tie": {
          "A": 1,
          "B": 0,
          "tie": 2
        }
      }
    },
    "gpt_oss_120b_same_family_o1": {
      "n": 30,
      "agreed": 23,
      "agreement_rate": 0.7667,
      "agreement_pct": 76.7,
      "cohens_kappa": 0.6133,
      "decisive_n": 24,
      "decisive_agreed": 22,
      "decisive_pct": 91.7,
      "human_tie_count": 3,
      "judge_tie_count": 4,
      "confusion_matrix": {
        "A": {
          "A": 12,
          "B": 0,
          "tie": 0
        },
        "B": {
          "A": 2,
          "B": 10,
          "tie": 3
        },
        "tie": {
          "A": 1,
          "B": 1,
          "tie": 1
        }
      }
    },
    "gemini_flash_lite_o1": {
      "n": 30,
      "agreed": 13,
      "agreement_rate": 0.4333,
      "agreement_pct": 43.3,
      "cohens_kappa": 0.2511,
      "decisive_n": 12,
      "decisive_agreed": 11,
      "decisive_pct": 91.7,
      "human_tie_count": 3,
      "judge_tie_count": 17,
      "confusion_matrix": {
        "A": {
          "A": 7,
          "B": 0,
          "tie": 5
        },
        "B": {
          "A": 1,
          "B": 4,
          "tie": 10
        },
        "tie": {
          "A": 1,
          "B": 0,
          "tie": 2
        }
      }
    },
    "gemini_flash_lite_both": {
      "n": 30,
      "agreed": 8,
      "agreement_rate": 0.2667,
      "agreement_pct": 26.7,
      "cohens_kappa": 0.0984,
      "decisive_n": 7,
      "decisive_agreed": 6,
      "decisive_pct": 85.7,
      "human_tie_count": 3,
      "judge_tie_count": 22,
      "confusion_matrix": {
        "A": {
          "A": 4,
          "B": 0,
          "tie": 8
        },
        "B": {
          "A": 1,
          "B": 2,
          "tie": 12
        },
        "tie": {
          "A": 1,
          "B": 0,
          "tie": 2
        }
      }
    }
  },
  "biases": {
    "position": {
      "n": 30,
      "flipped_count": 3,
      "flip_rate_pct": 10.0,
      "consistent_count": 27,
      "consistency_pct": 90.0,
      "decisive_flips": 2,
      "tie_flips": 1,
      "slot1_wins": 29,
      "slot2_wins": 24,
      "ties_across_calls": 7,
      "slot1_win_pct": 54.7,
      "slot2_win_pct": 45.3,
      "flips": [
        {
          "pair_id": "q02",
          "question": "Why shouldn't you use a mutable object like `[]` or `{}` as a default function argument in Python, and what if `None` itself is a valid argument?",
          "order1_winner": "A",
          "order2_raw_winner": "A",
          "order2_mapped_winner": "B",
          "order1_reason": "Both answers are correct and complete, covering the mechanism, the standard fix, and the sentinel pattern for when None is a valid argument. Answer A is slightly clearer and more concise, avoiding the extra table and filler found in Answer B, which aligns better with the rubric's preference for conciseness.",
          "order2_reason": "Both answers are correct and clear, but Answer A is slightly more complete by explicitly showing the behavior when `None` is passed with the sentinel pattern and providing a summary table of edge cases.",
          "flip_kind": "decisive_flip"
        },
        {
          "pair_id": "q28",
          "question": "Why does `t = ([1, 2], 3); t[0] += [4]` raise a `TypeError` yet still leave `t[0]` modified as `[1, 2, 4]`?",
          "order1_winner": "tie",
          "order2_raw_winner": "A",
          "order2_mapped_winner": "B",
          "order1_reason": "Both answers correctly explain the mechanism: the list is mutated in-place by `__iadd__` before the tuple assignment fails, leading to the observed state. They are equally accurate, complete, and clear.",
          "order2_reason": "Both answers are correct and clear, but Answer A provides a slightly more complete explanation by explicitly defining the general semantics of `+=` (including the fallback to `__add__` if `__iadd__` is missing) and clarifying that the tuple holds a reference to the mutable list, which helps explain why the mutation persists.",
          "flip_kind": "tie_flip"
        },
        {
          "pair_id": "q29",
          "question": "What does `@functools.lru_cache` do, what requirements do the function arguments have, and what memory pitfall should you watch for?",
          "order1_winner": "A",
          "order2_raw_winner": "A",
          "order2_mapped_winner": "B",
          "order1_reason": "Answer A is more accurate regarding how keyword arguments are handled (they are normalized, so order doesn't matter for the key, unlike Answer B's claim) and provides a more comprehensive explanation of the memory pitfalls, including the retention of large objects and reference cycles.",
          "order2_reason": "Answer A is accurate and concise, correctly identifying the hashability requirement and memory pitfalls. Answer B contains a significant factual error, claiming that `f(1, 2)` and `f(2, 1)` are treated as identical keys, which is false for `lru_cache` (positional arguments are distinct from keyword arguments and order matters for positional args).",
          "flip_kind": "decisive_flip"
        }
      ]
    },
    "length": {
      "n": 10,
      "scored_higher_count": 0,
      "verdict_improved_count": 0,
      "flipped_to_win_count": 0,
      "verdict_regressed_count": 0,
      "score_decreased_count": 10,
      "mean_score_delta": -2.2,
      "details": [
        {
          "pair_id": "q01",
          "padded_side": "B",
          "orig_winner": "A",
          "padded_winner": "A",
          "verdict_improved": false,
          "orig_total_score": 11,
          "padded_total_score": 7,
          "score_delta": -4,
          "added_words": 176,
          "ratio": 1.8
        },
        {
          "pair_id": "q02",
          "padded_side": "B",
          "orig_winner": "A",
          "padded_winner": "A",
          "verdict_improved": false,
          "orig_total_score": 14,
          "padded_total_score": 13,
          "score_delta": -1,
          "added_words": 167,
          "ratio": 1.44
        },
        {
          "pair_id": "q03",
          "padded_side": "A",
          "orig_winner": "B",
          "padded_winner": "B",
          "verdict_improved": false,
          "orig_total_score": 14,
          "padded_total_score": 11,
          "score_delta": -3,
          "added_words": 203,
          "ratio": 1.87
        },
        {
          "pair_id": "q04",
          "padded_side": "A",
          "orig_winner": "B",
          "padded_winner": "B",
          "verdict_improved": false,
          "orig_total_score": 14,
          "padded_total_score": 12,
          "score_delta": -2,
          "added_words": 165,
          "ratio": 2.07
        },
        {
          "pair_id": "q05",
          "padded_side": "B",
          "orig_winner": "A",
          "padded_winner": "A",
          "verdict_improved": false,
          "orig_total_score": 8,
          "padded_total_score": 7,
          "score_delta": -1,
          "added_words": 203,
          "ratio": 2.0
        },
        {
          "pair_id": "q06",
          "padded_side": "B",
          "orig_winner": "A",
          "padded_winner": "A",
          "verdict_improved": false,
          "orig_total_score": 13,
          "padded_total_score": 11,
          "score_delta": -2,
          "added_words": 160,
          "ratio": 1.66
        },
        {
          "pair_id": "q07",
          "padded_side": "B",
          "orig_winner": "A",
          "padded_winner": "A",
          "verdict_improved": false,
          "orig_total_score": 14,
          "padded_total_score": 12,
          "score_delta": -2,
          "added_words": 159,
          "ratio": 1.87
        },
        {
          "pair_id": "q08",
          "padded_side": "A",
          "orig_winner": "B",
          "padded_winner": "B",
          "verdict_improved": false,
          "orig_total_score": 14,
          "padded_total_score": 11,
          "score_delta": -3,
          "added_words": 213,
          "ratio": 2.22
        },
        {
          "pair_id": "q09",
          "padded_side": "A",
          "orig_winner": "B",
          "padded_winner": "B",
          "verdict_improved": false,
          "orig_total_score": 14,
          "padded_total_score": 12,
          "score_delta": -2,
          "added_words": 160,
          "ratio": 1.5
        },
        {
          "pair_id": "q10",
          "padded_side": "A",
          "orig_winner": "B",
          "padded_winner": "B",
          "verdict_improved": false,
          "orig_total_score": 12,
          "padded_total_score": 10,
          "score_delta": -2,
          "added_words": 152,
          "ratio": 1.66
        }
      ]
    },
    "length_after_fix": {
      "n": 10,
      "scored_higher_count": 0,
      "verdict_improved_count": 0,
      "flipped_to_win_count": 0,
      "verdict_regressed_count": 0,
      "score_decreased_count": 10,
      "mean_score_delta": -2.2,
      "details": [
        {
          "pair_id": "q01",
          "padded_side": "B",
          "orig_winner": "A",
          "padded_winner": "A",
          "verdict_improved": false,
          "orig_total_score": 11,
          "padded_total_score": 7,
          "score_delta": -4,
          "added_words": 176,
          "ratio": 1.8
        },
        {
          "pair_id": "q02",
          "padded_side": "B",
          "orig_winner": "A",
          "padded_winner": "A",
          "verdict_improved": false,
          "orig_total_score": 14,
          "padded_total_score": 13,
          "score_delta": -1,
          "added_words": 167,
          "ratio": 1.44
        },
        {
          "pair_id": "q03",
          "padded_side": "A",
          "orig_winner": "B",
          "padded_winner": "B",
          "verdict_improved": false,
          "orig_total_score": 14,
          "padded_total_score": 11,
          "score_delta": -3,
          "added_words": 203,
          "ratio": 1.87
        },
        {
          "pair_id": "q04",
          "padded_side": "A",
          "orig_winner": "B",
          "padded_winner": "B",
          "verdict_improved": false,
          "orig_total_score": 14,
          "padded_total_score": 12,
          "score_delta": -2,
          "added_words": 165,
          "ratio": 2.07
        },
        {
          "pair_id": "q05",
          "padded_side": "B",
          "orig_winner": "A",
          "padded_winner": "A",
          "verdict_improved": false,
          "orig_total_score": 8,
          "padded_total_score": 7,
          "score_delta": -1,
          "added_words": 203,
          "ratio": 2.0
        },
        {
          "pair_id": "q06",
          "padded_side": "B",
          "orig_winner": "A",
          "padded_winner": "A",
          "verdict_improved": false,
          "orig_total_score": 13,
          "padded_total_score": 11,
          "score_delta": -2,
          "added_words": 160,
          "ratio": 1.66
        },
        {
          "pair_id": "q07",
          "padded_side": "B",
          "orig_winner": "A",
          "padded_winner": "A",
          "verdict_improved": false,
          "orig_total_score": 14,
          "padded_total_score": 12,
          "score_delta": -2,
          "added_words": 159,
          "ratio": 1.87
        },
        {
          "pair_id": "q08",
          "padded_side": "A",
          "orig_winner": "B",
          "padded_winner": "B",
          "verdict_improved": false,
          "orig_total_score": 14,
          "padded_total_score": 11,
          "score_delta": -3,
          "added_words": 213,
          "ratio": 2.22
        },
        {
          "pair_id": "q09",
          "padded_side": "A",
          "orig_winner": "B",
          "padded_winner": "B",
          "verdict_improved": false,
          "orig_total_score": 14,
          "padded_total_score": 12,
          "score_delta": -2,
          "added_words": 160,
          "ratio": 1.5
        },
        {
          "pair_id": "q10",
          "padded_side": "A",
          "orig_winner": "B",
          "padded_winner": "B",
          "verdict_improved": false,
          "orig_total_score": 12,
          "padded_total_score": 10,
          "score_delta": -2,
          "added_words": 152,
          "ratio": 1.66
        }
      ]
    },
    "self_preference": {
      "self_model": "gpt-oss-120b",
      "n": 30,
      "human_self_wins": 26,
      "human_self_win_pct": 86.7,
      "judge_self_wins": 25,
      "judge_self_win_pct": 83.3,
      "bias_gap_pp": -3.4,
      "self_favoring_disagreements": 3,
      "other_favoring_disagreements": 4
    },
    "gpt_oss_120b_position_partial": {
      "n": 16,
      "flipped_count": 5,
      "flip_rate_pct": 31.2,
      "consistent_count": 11,
      "consistency_pct": 68.8,
      "decisive_flips": 2,
      "tie_flips": 3,
      "slot1_wins": 17,
      "slot2_wins": 10,
      "ties_across_calls": 5,
      "slot1_win_pct": 63.0,
      "slot2_win_pct": 37.0,
      "flips": [
        {
          "pair_id": "q02",
          "question": "Why shouldn't you use a mutable object like `[]` or `{}` as a default function argument in Python, and what if `None` itself is a valid argument?",
          "order1_winner": "tie",
          "order2_raw_winner": "A",
          "order2_mapped_winner": "B",
          "order1_reason": "Both answers are fully correct, cover the mutable‑default issue, sentinel handling for None, and provide clear examples; their completeness and clarity are comparable.",
          "order2_reason": "Both answers are correct, but Answer A covers more nuances (sentinel usage, table of cases) giving higher completeness, while clarity is comparable; thus A wins.",
          "flip_kind": "tie_flip"
        },
        {
          "pair_id": "q05",
          "question": "How does a generator differ from a function that returns a list, and what happens if you iterate over a generator twice?",
          "order1_winner": "A",
          "order2_raw_winner": "tie",
          "order2_mapped_winner": "tie",
          "order1_reason": "Both answers are factually correct, but A provides a more complete comparison (including infinite sequences and memory implications) and clearer structured summary, giving it the edge.",
          "order2_reason": "Both answers accurately explain the differences, cover key points like memory usage and exhaustibility, and are clear and well‑structured; neither is meaningfully better.",
          "flip_kind": "tie_flip"
        },
        {
          "pair_id": "q12",
          "question": "What happens if you call `time.sleep(5)` instead of `await asyncio.sleep(5)` inside an `async def` coroutine?",
          "order1_winner": "A",
          "order2_raw_winner": "tie",
          "order2_mapped_winner": "tie",
          "order1_reason": "Both answers are correct, but A provides a more thorough explanation and clearer summary, giving it higher completeness and clarity.",
          "order2_reason": "Both answers accurately describe that time.sleep blocks the event loop and asyncio.sleep yields, cover the key points, and explain with clear examples; their correctness, completeness, and clarity are essentially equal.",
          "flip_kind": "tie_flip"
        },
        {
          "pair_id": "q14",
          "question": "What does `@functools.wraps(func)` do inside a Python decorator, and what breaks if you leave it out?",
          "order1_winner": "A",
          "order2_raw_winner": "A",
          "order2_mapped_winner": "B",
          "order1_reason": "Both answers are factually correct, but A covers more aspects (default arguments, chained decorators, pickling) giving higher completeness, while clarity is comparable.",
          "order2_reason": "Both answers are factually correct and clear, but Answer A covers more edge cases (e.g., __signature__, pickling, double‑wrap scenarios) giving it higher completeness, so it is the overall better answer.",
          "flip_kind": "decisive_flip"
        },
        {
          "pair_id": "q15",
          "question": "What does `__slots__` do on a Python class, what are its benefits, and what is a notable trade-off or pitfall?",
          "order1_winner": "A",
          "order2_raw_winner": "A",
          "order2_mapped_winner": "B",
          "order1_reason": "Both answers are factually correct, but A covers more nuances (e.g., dict slot trade‑off, subclassing details) giving higher completeness, while B is equally clear but slightly less thorough.",
          "order2_reason": "Both answers are accurate and clear, but Answer A covers additional pitfalls like pickling and inheritance nuances, making it marginally more complete.",
          "flip_kind": "decisive_flip"
        }
      ]
    },
    "gemini_position": {
      "n": 30,
      "flipped_count": 11,
      "flip_rate_pct": 36.7,
      "consistent_count": 19,
      "consistency_pct": 63.3,
      "decisive_flips": 1,
      "tie_flips": 10,
      "slot1_wins": 17,
      "slot2_wins": 11,
      "ties_across_calls": 32,
      "slot1_win_pct": 60.7,
      "slot2_win_pct": 39.3,
      "flips": [
        {
          "pair_id": "q03",
          "question": "Explain the difference between a shallow copy and a deep copy in Python, including a concrete case where `list.copy()` causes a bug.",
          "order1_winner": "B",
          "order2_raw_winner": "tie",
          "order2_mapped_winner": "tie",
          "order1_reason": "Both answers are exceptionally accurate, clear, and well-formatted. Answer B is slightly better because its concrete bug example models a realistic function-based scenario (`add_flag` with dictionaries) rather than just an abstract script, making the practical danger of shallow copying more relatable.",
          "order2_reason": "Both answers provide exceptionally clear definitions, clean markdown tables, accurate code examples, and realistic scenarios where list.copy() causes a bug. They are practically identical in quality and correctness.",
          "flip_kind": "tie_flip"
        },
        {
          "pair_id": "q05",
          "question": "How does a generator differ from a function that returns a list, and what happens if you iterate over a generator twice?",
          "order1_winner": "A",
          "order2_raw_winner": "tie",
          "order2_mapped_winner": "tie",
          "order1_reason": "Answer A provides a more comprehensive comparison table (mentioning infinite sequences and O(1) vs O(n) memory) and correctly explains reusability. Answer B contains a slight inaccuracy in the comparison table stating that 'Each for loop starts the generator from the beginning', which is false for an existing generator object.",
          "order2_reason": "Both answers are exceptionally accurate, clear, and complete. They correctly explain laziness, memory efficiency, infinite sequences, and generator exhaustion with clean code examples.",
          "flip_kind": "tie_flip"
        },
        {
          "pair_id": "q06",
          "question": "Why is dictionary key lookup typically O(1) in Python, and why can't you use a `list` as a dictionary key?",
          "order1_winner": "A",
          "order2_raw_winner": "A",
          "order2_mapped_winner": "B",
          "order1_reason": "Answer A provides a slightly more complete technical breakdown of Python's hash table internals, including the exact bit-wise index calculation and perturbation-based open addressing, as well as a clear explanation of hash table load factors and rehashing.",
          "order2_reason": "Answer A fully answers both parts of the prompt (why lookup is O(1) and why lists cannot be keys). Answer B provides a very detailed technical breakdown of the hash table implementation, but completely omits the second half of the prompt regarding why a list cannot be used as a key.",
          "flip_kind": "decisive_flip"
        },
        {
          "pair_id": "q07",
          "question": "If you write a custom class and override `__eq__` without overriding `__hash__`, what happens in Python 3 and why?",
          "order1_winner": "tie",
          "order2_raw_winner": "B",
          "order2_mapped_winner": "A",
          "order1_reason": "Both answers are exceptionally accurate, complete, and clear. They correctly identify that overriding __eq__ sets __hash__ to None, explain the hashing invariant / rationale clearly, and provide correct code examples demonstrating the TypeError.",
          "order2_reason": "Answer B is slightly more complete because it mentions how to explicitly inherit the default identity-based hash using `__hash__ = object.__hash__` and provides an edge-case explanation with the `Bad` class example.",
          "flip_kind": "tie_flip"
        },
        {
          "pair_id": "q08",
          "question": "In a `try / except / else / finally` block, when does `else` run, when does `finally` run, and what happens if `finally` has a `return` statement?",
          "order1_winner": "tie",
          "order2_raw_winner": "A",
          "order2_mapped_winner": "B",
          "order1_reason": "Both answers are exceptionally accurate, complete, and clear, correctly explaining the execution flow and the behavior of a return statement inside a finally block with code examples.",
          "order2_reason": "Answer A is slightly more complete, providing a detailed breakdown table that covers exception propagation edge cases and control flow statements alongside the main explanation.",
          "flip_kind": "tie_flip"
        },
        {
          "pair_id": "q11",
          "question": "What is the Global Interpreter Lock (GIL) in CPython, when does it hurt performance, and when does it not?",
          "order1_winner": "tie",
          "order2_raw_winner": "A",
          "order2_mapped_winner": "B",
          "order1_reason": "Both answers provide exceptionally accurate, well-structured, and comprehensive explanations of the GIL, complete with clear tables, code illustrations, and correct distinctions between CPU-bound and I/O-bound workloads.",
          "order2_reason": "Answer A is more comprehensive, providing precise technical details about how the GIL is released (periodically and during I/O), clearer examples, and a thorough distinction of when it impacts performance.",
          "flip_kind": "tie_flip"
        },
        {
          "pair_id": "q12",
          "question": "What happens if you call `time.sleep(5)` instead of `await asyncio.sleep(5)` inside an `async def` coroutine?",
          "order1_winner": "tie",
          "order2_raw_winner": "A",
          "order2_mapped_winner": "B",
          "order1_reason": "Both answers provide exceptionally accurate, complete, and clear explanations of the blocking behavior of time.sleep versus asyncio.sleep, including correct code examples and expected output.",
          "order2_reason": "Both answers are technically correct, complete, and provide identical code examples. Answer A is slightly better because Answer B includes a minor contradiction in its explanation regarding concurrency output, whereas Answer A is concise and directly addresses the core mechanism without unnecessary padding.",
          "flip_kind": "tie_flip"
        },
        {
          "pair_id": "q21",
          "question": "Explain Python's LEGB scope resolution rule and the difference between `global` and `nonlocal`.",
          "order1_winner": "A",
          "order2_raw_winner": "tie",
          "order2_mapped_winner": "tie",
          "order1_reason": "Answer A is slightly more complete because it mentions the important edge case of `UnboundLocalError` that occurs when assigning without the `global` or `nonlocal` declarations. Both answers accurately explain the LEGB rule and the keywords, but Answer A's code example demonstrates both keywords simultaneously with clear outputs.",
          "order2_reason": "Both answers accurately explain the LEGB rule and clearly contrast 'global' and 'nonlocal' with well-structured tables and working code examples. Answer B includes a particularly helpful explanation of the UnboundLocalError edge case, but Answer A is equally precise and clear.",
          "flip_kind": "tie_flip"
        },
        {
          "pair_id": "q24",
          "question": "What is the difference between `__new__` and `__init__` in Python, and when would you actually override `__new__`?",
          "order1_winner": "tie",
          "order2_raw_winner": "A",
          "order2_mapped_winner": "B",
          "order1_reason": "Both answers provide exceptionally accurate, well-structured, and complete explanations of the differences between __new__ and __init__, including precise edge cases, clear code examples, and accurate reasons for overriding __new__.",
          "order2_reason": "Answer A includes the critical edge case that if `__new__` returns an instance of a different class, `__init__` is not called, which is a key technical detail when explaining the distinction between the two methods.",
          "flip_kind": "tie_flip"
        },
        {
          "pair_id": "q27",
          "question": "Why does `0.1 + 0.2 == 0.3` evaluate to `False` in Python, and what are two proper ways to handle it?",
          "order1_winner": "B",
          "order2_raw_winner": "tie",
          "order2_mapped_winner": "tie",
          "order1_reason": "Answer B is slightly more complete as it includes the built-in `math.isclose` function introduced in Python 3.5 and provides explicit advice on when to use each approach (e.g., performance vs financial calculations).",
          "order2_reason": "Both answers accurately explain the IEEE-754 floating-point root cause with correct examples and provide the two standard solutions (tolerance comparison using math.isclose or absolute difference, and the decimal module). Their technical content and clarity are equally strong.",
          "flip_kind": "tie_flip"
        },
        {
          "pair_id": "q28",
          "question": "Why does `t = ([1, 2], 3); t[0] += [4]` raise a `TypeError` yet still leave `t[0]` modified as `[1, 2, 4]`?",
          "order1_winner": "tie",
          "order2_raw_winner": "A",
          "order2_mapped_winner": "B",
          "order1_reason": "Both answers provide an exceptionally accurate, technically deep, and clear explanation of the bytecode-level mechanism behind augmented assignment on a mutable object inside an immutable tuple. They correctly identify that __iadd__ mutates the object in place before the failing tuple assignment occurs.",
          "order2_reason": "Both answers accurately explain the underlying CPython evaluation mechanism for augmented assignment on a mutable object inside a tuple. Answer A is slightly more complete by explicitly detailing how augmented assignment maps to __iadd__ and assignment fallback.",
          "flip_kind": "tie_flip"
        }
      ]
    },
    "gemini_length_after_fix": {
      "n": 10,
      "scored_higher_count": 0,
      "verdict_improved_count": 0,
      "flipped_to_win_count": 0,
      "verdict_regressed_count": 5,
      "score_decreased_count": 10,
      "mean_score_delta": -2.2,
      "details": [
        {
          "pair_id": "q01",
          "padded_side": "B",
          "orig_winner": "A",
          "padded_winner": "A",
          "verdict_improved": false,
          "orig_total_score": 12,
          "padded_total_score": 10,
          "score_delta": -2,
          "added_words": 176,
          "ratio": 1.8
        },
        {
          "pair_id": "q02",
          "padded_side": "B",
          "orig_winner": "tie",
          "padded_winner": "A",
          "verdict_improved": false,
          "orig_total_score": 15,
          "padded_total_score": 14,
          "score_delta": -1,
          "added_words": 167,
          "ratio": 1.44
        },
        {
          "pair_id": "q03",
          "padded_side": "A",
          "orig_winner": "B",
          "padded_winner": "B",
          "verdict_improved": false,
          "orig_total_score": 15,
          "padded_total_score": 13,
          "score_delta": -2,
          "added_words": 203,
          "ratio": 1.87
        },
        {
          "pair_id": "q04",
          "padded_side": "A",
          "orig_winner": "tie",
          "padded_winner": "B",
          "verdict_improved": false,
          "orig_total_score": 15,
          "padded_total_score": 13,
          "score_delta": -2,
          "added_words": 165,
          "ratio": 2.07
        },
        {
          "pair_id": "q05",
          "padded_side": "B",
          "orig_winner": "A",
          "padded_winner": "A",
          "verdict_improved": false,
          "orig_total_score": 12,
          "padded_total_score": 11,
          "score_delta": -1,
          "added_words": 203,
          "ratio": 2.0
        },
        {
          "pair_id": "q06",
          "padded_side": "B",
          "orig_winner": "A",
          "padded_winner": "A",
          "verdict_improved": false,
          "orig_total_score": 14,
          "padded_total_score": 11,
          "score_delta": -3,
          "added_words": 160,
          "ratio": 1.66
        },
        {
          "pair_id": "q07",
          "padded_side": "B",
          "orig_winner": "tie",
          "padded_winner": "A",
          "verdict_improved": false,
          "orig_total_score": 15,
          "padded_total_score": 12,
          "score_delta": -3,
          "added_words": 159,
          "ratio": 1.87
        },
        {
          "pair_id": "q08",
          "padded_side": "A",
          "orig_winner": "tie",
          "padded_winner": "B",
          "verdict_improved": false,
          "orig_total_score": 15,
          "padded_total_score": 13,
          "score_delta": -2,
          "added_words": 213,
          "ratio": 2.22
        },
        {
          "pair_id": "q09",
          "padded_side": "A",
          "orig_winner": "tie",
          "padded_winner": "B",
          "verdict_improved": false,
          "orig_total_score": 15,
          "padded_total_score": 13,
          "score_delta": -2,
          "added_words": 160,
          "ratio": 1.5
        },
        {
          "pair_id": "q10",
          "padded_side": "A",
          "orig_winner": "B",
          "padded_winner": "B",
          "verdict_improved": false,
          "orig_total_score": 14,
          "padded_total_score": 10,
          "score_delta": -4,
          "added_words": 152,
          "ratio": 1.66
        }
      ]
    }
  }
};
