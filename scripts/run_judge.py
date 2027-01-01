#!/usr/bin/env python3
"""Day 1: Judge all pairs at temperature=0 with strict JSON output."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.io_utils import parse_judge_json, read_json, read_jsonl, write_jsonl
from src.metrics import invert_winner
from src.prompts import build_judge_messages, load_rubric
from src.providers import ModelSpec, call_llm


def judge_pair(
    spec: ModelSpec,
    pair: dict,
    rubric_text: str,
    *,
    swap_order: bool = False,
    anti_length: bool = False,
    max_parse_retries: int = 2,
) -> dict:
    shown_a = pair["answer_b"] if swap_order else pair["answer_a"]
    shown_b = pair["answer_a"] if swap_order else pair["answer_b"]

    system, user = build_judge_messages(
        question=pair["question"],
        answer_a=shown_a,
        answer_b=shown_b,
        rubric_text=rubric_text,
        anti_length=anti_length,
    )

    last_err: Exception | None = None
    raw_text = ""
    latency_ms = 0
    parsed: dict = {}

    for attempt in range(max_parse_retries + 1):
        prompt_user = user
        if attempt > 0:
            prompt_user += (
                "\nREMINDER: Your previous output could not be parsed as valid JSON. "
                "Return ONLY the raw JSON object with keys scores_a, scores_b, winner, reason."
            )
        raw_text, latency_ms = call_llm(
            spec,
            system,
            prompt_user,
            temperature=0.0,
            json_mode=True,
            max_tokens=1800,
        )
        try:
            parsed = parse_judge_json(raw_text)
            last_err = None
            break
        except ValueError as exc:
            last_err = exc

    if last_err is not None:
        raise RuntimeError(
            f"Failed to parse judge JSON for {pair['pair_id']} after {max_parse_retries + 1} attempts: "
            f"{last_err}\nRaw output: {raw_text[:300]}"
        )

    raw_winner = parsed["winner"]
    mapped_winner = invert_winner(raw_winner) if swap_order else raw_winner

    # Map rubric totals back to original (A, B) frame
    orig_total_a = parsed.get("total_b") if swap_order else parsed.get("total_a")
    orig_total_b = parsed.get("total_a") if swap_order else parsed.get("total_b")
    orig_scores_a = parsed.get("scores_b") if swap_order else parsed.get("scores_a")
    orig_scores_b = parsed.get("scores_a") if swap_order else parsed.get("scores_b")

    return {
        "pair_id": pair["pair_id"],
        "question": pair["question"],
        "judge_model": spec.display_label(),
        "judge_family": spec.resolved_family(),
        "swapped": swap_order,
        "anti_length": anti_length,
        "raw_winner": raw_winner,
        "mapped_winner": mapped_winner,
        "scores_a": orig_scores_a,
        "scores_b": orig_scores_b,
        "total_a": orig_total_a,
        "total_b": orig_total_b,
        "reason": parsed.get("reason", ""),
        "latency_ms": latency_ms,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Run LLM judge on answer pairs (temp=0, JSON).")
    parser.add_argument("--config", type=Path, default=None)
    parser.add_argument("--pairs", type=Path, default=PROJECT_ROOT / "data" / "pairs.jsonl")
    parser.add_argument("--rubric", type=Path, default=PROJECT_ROOT / "rubric.md")
    parser.add_argument("--out", type=Path, default=PROJECT_ROOT / "results" / "judge_baseline.jsonl")
    parser.add_argument("--judge-key", default="baseline_judge", help="Key in config.json")
    parser.add_argument("--provider", default=None)
    parser.add_argument("--model", default=None)
    parser.add_argument("--family", default=None)
    parser.add_argument("--label", default=None)
    parser.add_argument("--swap", action="store_true", help="Present Answer B first and Answer A second.")
    parser.add_argument("--anti-length", action="store_true", help="Include anti-length-bias instruction.")
    args = parser.parse_args()

    cfg = read_json(args.config) if args.config else {}
    block = cfg.get(args.judge_key, {})
    provider = args.provider or block.get("provider")
    model = args.model or block.get("model")
    family = args.family or block.get("family", "")
    label = args.label or block.get("label", "")
    if not provider or not model:
        raise ValueError("Provide --provider/--model or set the judge block in config.json.")

    spec = ModelSpec(provider=provider, model=model, family=family, label=label)
    rubric_text = load_rubric(args.rubric)
    pairs = read_jsonl(args.pairs)

    order_label = "swapped (B, A)" if args.swap else "original (A, B)"
    print(f"Judging {len(pairs)} pairs with {spec.display_label()} [{order_label}, anti_length={args.anti_length}]...")

    results: list[dict] = []
    for idx, pair in enumerate(pairs, start=1):
        verdict = judge_pair(
            spec,
            pair,
            rubric_text,
            swap_order=args.swap,
            anti_length=args.anti_length,
        )
        results.append(verdict)
        print(
            f"  [{idx:02d}/{len(pairs)}] {pair['pair_id']}: raw={verdict['raw_winner']} "
            f"mapped={verdict['mapped_winner']} ({verdict['latency_ms']}ms)"
        )

    write_jsonl(args.out, results)
    print(f"\nSaved {len(results)} verdicts -> {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
