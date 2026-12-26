"""Markdown report and README-snippet builder for LLM-as-judge audit results."""

from __future__ import annotations

from typing import Any


def _excerpt(text: str, limit: int = 240) -> str:
    clean = " ".join(text.split())
    if len(clean) <= limit:
        return clean
    return clean[: limit - 1].rstrip() + "…"


def format_headline_line(summary: dict[str, Any]) -> str:
    base = summary["agreement"]["baseline"]
    pos = summary["biases"]["position"]
    # Prefer the both-orders ablation Z/30 when available, else final fixed
    both = summary["agreement"].get("both_orders_only") or summary["agreement"].get("fixed_all")
    n = base["n"]
    return (
        f"Judge agreed with me on {base['agreed']}/{n}; "
        f"swapping answer order changed {pos['flipped_count']} verdicts; "
        f"judging in both orders raised agreement to {both['agreed']}/{n}."
    )


def _select_flip_examples(
    position_stats: dict[str, Any],
    pairs_by_id: dict[str, dict[str, Any]],
    limit: int = 2,
) -> list[dict[str, Any]]:
    flips = position_stats.get("flips") or []
    # Prioritize decisive A <-> B flips over tie flips for clearer examples
    ordered = sorted(flips, key=lambda x: (0 if x.get("flip_kind") == "decisive_flip" else 1, x["pair_id"]))
    examples: list[dict[str, Any]] = []
    for f in ordered[:limit]:
        pair = pairs_by_id.get(f["pair_id"], {})
        examples.append(
            {
                **f,
                "answer_a_excerpt": _excerpt(pair.get("answer_a", "")),
                "answer_b_excerpt": _excerpt(pair.get("answer_b", "")),
            }
        )
    return examples


def render_report_markdown(
    summary: dict[str, Any],
    pairs_by_id: dict[str, dict[str, Any]],
) -> str:
    headline = format_headline_line(summary)
    is_mock = bool(summary.get("synthetic_mock_run"))
    banner = (
        "> **NOTE: SYNTHETIC MOCK RUN** — Numbers below were generated with `--provider mock` "
        "to verify the pipeline end to end. Replace with a real API run before publishing!\n\n"
        if is_mock
        else ""
    )

    lines: list[str] = [
        "# LLM-as-Judge Audit Report",
        "",
        banner.rstrip() if banner else "",
        f"> **Headline:** \"{headline}\"",
        "",
        "## 1. Agreement Before & After Fixes",
        "",
        "| Run / Configuration | Agreement | % | Cohen's κ | Decisive Agree | Judge Ties |",
        "| --- | ---: | ---: | ---: | ---: | ---: |",
    ]

    row_specs = [
        ("baseline", "Baseline (single order, default prompt)"),
        ("both_orders_only", "+ Fix 1: Both-orders consistency"),
        ("anti_length_only", "+ Fix 2: Anti-length prompt (single order)"),
        ("both_and_anti_length", "+ Fix 1 + 2: Both orders + anti-length"),
        ("fixed_all", "+ Fix 1 + 2 + 3: Cross-family judge, both orders, anti-length"),
    ]
    for key, label in row_specs:
        m = summary["agreement"].get(key)
        if not m:
            continue
        lines.append(
            f"| {label} | {m['agreed']}/{m['n']} | {m['agreement_pct']:.1f}% | "
            f"{m['cohens_kappa']:.3f} | {m['decisive_agreed']}/{m['decisive_n']} | {m['judge_tie_count']} |"
        )

    pos = summary["biases"]["position"]
    length = summary["biases"]["length"]
    self_pref = summary["biases"].get("self_preference")

    lines += [
        "",
        "## 2. Bias Audit Summary",
        "",
        "| Bias Test | Result | Details |",
        "| --- | ---: | --- |",
        (
            f"| **Position bias** (swap B→A) | **{pos['flipped_count']}/{pos['n']} flipped** "
            f"({pos['flip_rate_pct']:.1f}%) | {pos['decisive_flips']} A↔B flips, {pos['tie_flips']} tie flips; "
            f"slot 1 won {pos['slot1_win_pct']:.1f}% of decisive calls |"
        ),
        (
            f"| **Length bias** (zero-info padding) | **{length['scored_higher_count']}/{length['n']} scored higher** "
            f"| {length['verdict_improved_count']}/{length['n']} verdict improved "
            f"({length['flipped_to_win_count']} flipped to win); mean Δscore = {length['mean_score_delta']} |"
        ),
    ]

    if self_pref:
        lines.append(
            f"| **Self-preference** (`{self_pref['self_model']}` as judge) | "
            f"**{self_pref['judge_self_wins']}/{self_pref['n']}** ({self_pref['judge_self_win_pct']:.1f}%) vs "
            f"human **{self_pref['human_self_wins']}/{self_pref['n']}** ({self_pref['human_self_win_pct']:.1f}%) | "
            f"Gap = {self_pref['bias_gap_pp']:+.1f} pp ({self_pref['self_favoring_disagreements']} self-favoring disagreements) |"
        )

    if summary["biases"].get("length_after_fix"):
        lf = summary["biases"]["length_after_fix"]
        lines.append(
            f"| **Length bias (after fix)** | **{lf['scored_higher_count']}/{lf['n']} scored higher** "
            f"| {lf['verdict_improved_count']}/{lf['n']} verdict improved; mean Δscore = {lf['mean_score_delta']} |"
        )

    lines += [
        "",
        "## 3. Two Real Examples of Flipped Verdicts (Position Bias)",
        "",
    ]

    examples = _select_flip_examples(pos, pairs_by_id, limit=2)
    if not examples:
        lines.append("_No verdicts flipped when answer order was swapped in this run._")
    else:
        for idx, ex in enumerate(examples, start=1):
            lines += [
                f"### Example {idx}: `{ex['pair_id']}` ({ex['flip_kind'].replace('_', ' ')})",
                f"- **Question:** {ex['question']}",
                f"- **Answer A (excerpt):** {ex['answer_a_excerpt']}",
                f"- **Answer B (excerpt):** {ex['answer_b_excerpt']}",
                f"- **Order 1 (A then B):** Winner = **{ex['order1_winner']}** — _{ex['order1_reason']}_",
                (
                    f"- **Order 2 (B then A):** Raw = `{ex['order2_raw_winner']}` → "
                    f"Mapped Winner = **{ex['order2_mapped_winner']}** — _{ex['order2_reason']}_"
                ),
                "",
            ]

    meta = summary.get("models", {})
    if meta:
        lines += [
            "## 4. Model Configuration",
            "",
            f"- **Model A:** `{meta.get('model_a', '')}` (family: `{meta.get('model_a_family', '')}`)",
            f"- **Model B:** `{meta.get('model_b', '')}` (family: `{meta.get('model_b_family', '')}`)",
            f"- **Baseline judge:** `{meta.get('baseline_judge', '')}` (family: `{meta.get('baseline_judge_family', '')}`)",
            f"- **Fixed judge:** `{meta.get('fixed_judge', '')}` (family: `{meta.get('fixed_judge_family', '')}`, cross-family: `{meta.get('fixed_is_cross_family', '')}`)",
            "",
        ]

    return "\n".join(lines).strip() + "\n"
