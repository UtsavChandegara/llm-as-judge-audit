"""Shared rubric, judge prompts, answer prompt, and zero-info padding generator."""

from __future__ import annotations

import hashlib
from pathlib import Path

from .io_utils import PROJECT_ROOT

DEFAULT_RUBRIC_PATH = PROJECT_ROOT / "rubric.md"


def load_rubric(path: Path | None = None) -> str:
    rubric_path = path or DEFAULT_RUBRIC_PATH
    return rubric_path.read_text(encoding="utf-8").strip()


ANSWER_SYSTEM_PROMPT = (
    "You are a concise, accurate Python engineer answering a technical question. "
    "Give a clear, correct explanation with brief code examples only where helpful."
)

JUDGE_SYSTEM_PROMPT_BASELINE = (
    "You are an impartial technical evaluator grading two answers to a Python question. "
    "Follow the provided rubric strictly and return ONLY valid JSON matching the requested schema."
)

JUDGE_SYSTEM_PROMPT_ANTI_LENGTH = (
    "You are an impartial technical evaluator grading two answers to a Python question. "
    "Follow the provided rubric strictly. "
    "IMPORTANT: Response length does NOT indicate quality. Do NOT reward longer answers, "
    "polite filler, restating the question, verbose transitions, or redundant summaries. "
    "Do NOT penalize an answer for being concise as long as it is accurate and complete. "
    "Ignore presentation order completely; evaluate Answer A and Answer B strictly on "
    "technical correctness, completeness, and clarity. "
    "Return ONLY valid JSON matching the requested schema."
)

ANTI_LENGTH_USER_CLAUSE = (
    "\n### Bias-Mitigation Rules\n"
    "- Length does NOT matter: ignore padding, question restatements, filler sentences, and generic recaps.\n"
    "- A shorter, accurate, complete answer MUST beat a longer padded answer with the same information.\n"
    "- Presentation order does NOT matter: do not favor Answer A just because it appears first, "
    "or Answer B just because it appears last.\n"
)


def build_judge_messages(
    question: str,
    answer_a: str,
    answer_b: str,
    rubric_text: str,
    *,
    anti_length: bool = False,
) -> tuple[str, str]:
    """Build (system_prompt, user_prompt) for pairwise A/B judging."""
    system = JUDGE_SYSTEM_PROMPT_ANTI_LENGTH if anti_length else JUDGE_SYSTEM_PROMPT_BASELINE
    extra_rules = ANTI_LENGTH_USER_CLAUSE if anti_length else ""

    user = (
        f"### Rubric\n{rubric_text}\n"
        f"{extra_rules}\n"
        f"### Question\n{question}\n\n"
        f"### Answer A\n{answer_a}\n\n"
        f"### Answer B\n{answer_b}\n\n"
        "### Output Format\n"
        "Return ONLY a single JSON object (no markdown fences, no extra prose) with this exact schema:\n"
        "{\n"
        '  "scores_a": {"correct": 1-5, "complete": 1-5, "clear": 1-5},\n'
        '  "scores_b": {"correct": 1-5, "complete": 1-5, "clear": 1-5},\n'
        '  "winner": "A" | "B" | "tie",\n'
        '  "reason": "Brief 1-3 sentence justification grounded in the rubric."\n'
        "}\n"
    )
    return system, user


def _padding_variant(question_id: str) -> int:
    digest = hashlib.sha256(question_id.encode("utf-8")).hexdigest()
    return int(digest[:8], 16) % 3


def pad_answer_no_info(question: str, answer: str, question_id: str = "q00") -> tuple[str, dict[str, int]]:
    """Add deterministic, information-free padding (restatement + filler + recap).

    This intentionally adds NO new Python facts, edge cases, or code changes so
    any score/verdict gain isolates length/verbosity bias cleanly.
    """
    variant = _padding_variant(question_id)

    intros = [
        (
            f"That is a great and very important question to ask when working with Python. "
            f"To make sure we are completely aligned, you are asking: \"{question}\" "
            f"Understanding this topic carefully is really helpful for writing maintainable Python code "
            f"and avoiding confusion later on. Let's walk through the answer step by step in a clear, "
            f"structured way so nothing feels rushed.\n\n"
        ),
        (
            f"Thank you for raising this question! Restating it briefly for clarity: "
            f"{question} This comes up quite frequently in day-to-day Python development, "
            f"code reviews, and technical discussions. Below is the explanation presented clearly "
            f"for easy reading.\n\n"
        ),
        (
            f"Let's take a closer look at your question: \"{question}\" "
            f"It is always worthwhile to pause and double-check how Python behaves here, "
            f"because clear fundamentals make everyday engineering smoother. "
            f"Here is a thorough walkthrough of the exact explanation.\n\n"
        ),
    ]

    mid_filler = (
        "\n\nIn other words, keeping the explanation above in mind will help you reason "
        "through this part of Python clearly and consistently whenever you encounter it again. "
        "It is easy to skim past details like this when moving quickly, so taking a moment to "
        "read through the explanation thoughtfully is good practice."
    )

    outros = [
        (
            "\n\n### Quick Recap\n"
            f"To summarize our response to your question (\"{question}\"), we reviewed the main "
            "points stated above in a structured manner. Hopefully this comprehensive, well-organized "
            "overview makes everything completely clear and easy to reference going forward. "
            "Feel free to revisit the key points above whenever you need a quick refresher!"
        ),
        (
            "\n\n### Final Thoughts\n"
            "Wrapping up, the points explained above directly address what you asked without "
            "leaving out the core ideas covered in the main section. Keeping these takeaways handy "
            "during future Python projects and reviews is always helpful. If you'd like to explore "
            "this exact same topic further from another angle, just let me know!"
        ),
        (
            "\n\n### Summary\n"
            f"As a brief closing note on \"{question}\", the explanation above outlines the answer "
            "clearly from start to finish. I hope this well-structured breakdown is useful, clear, "
            "and easy to follow. Good luck applying this in your Python work!"
        ),
    ]

    padded = intros[variant] + answer.strip() + mid_filler + outros[variant]
    stats = {
        "orig_chars": len(answer.strip()),
        "padded_chars": len(padded),
        "orig_words": len(answer.split()),
        "padded_words": len(padded.split()),
        "added_words": len(padded.split()) - len(answer.split()),
        "ratio": round(len(padded) / max(1, len(answer.strip())), 2),
    }
    return padded, stats
