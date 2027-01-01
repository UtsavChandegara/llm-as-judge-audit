#!/usr/bin/env python3
"""Day 1: Generate answers from two models for 30 questions -> answers.jsonl & pairs.jsonl."""

from __future__ import annotations

import argparse
import random
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.io_utils import read_json, read_jsonl, write_jsonl
from src.prompts import ANSWER_SYSTEM_PROMPT
from src.providers import ModelSpec, call_llm


def _load_model_spec(cfg: dict, key: str, prefix: str, args: argparse.Namespace) -> ModelSpec:
    block = cfg.get(key, {})
    provider = getattr(args, f"{prefix}_provider") or block.get("provider")
    model = getattr(args, f"{prefix}_model") or block.get("model")
    family = getattr(args, f"{prefix}_family") or block.get("family", "")
    label = getattr(args, f"{prefix}_label") or block.get("label", "")
    if not provider or not model:
        raise ValueError(f"Missing provider/model for {key}. Pass --{prefix}-provider/--{prefix}-model or set config.json.")
    return ModelSpec(provider=provider, model=model, family=family, label=label)


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate 30 answer pairs from two models.")
    parser.add_argument("--config", type=Path, default=None, help="Path to config.json (optional).")
    parser.add_argument("--questions", type=Path, default=PROJECT_ROOT / "data" / "questions.jsonl")
    parser.add_argument("--answers-out", type=Path, default=PROJECT_ROOT / "data" / "answers.jsonl")
    parser.add_argument("--pairs-out", type=Path, default=PROJECT_ROOT / "data" / "pairs.jsonl")
    parser.add_argument("--model-a-provider", default=None)
    parser.add_argument("--model-a-model", default=None)
    parser.add_argument("--model-a-family", default=None)
    parser.add_argument("--model-a-label", default=None)
    parser.add_argument("--model-b-provider", default=None)
    parser.add_argument("--model-b-model", default=None)
    parser.add_argument("--model-b-family", default=None)
    parser.add_argument("--model-b-label", default=None)
    parser.add_argument("--temperature", type=float, default=0.3)
    parser.add_argument("--max-tokens", type=int, default=1400)
    parser.add_argument("--limit", type=int, default=None, help="Optional limit for quick testing.")
    parser.add_argument("--seed", type=int, default=42, help="Seed for randomizing Answer A / B slot assignment.")
    args = parser.parse_args()

    cfg = read_json(args.config) if args.config else {}
    spec_a = _load_model_spec(cfg, "model_a", "model_a", args)
    spec_b = _load_model_spec(cfg, "model_b", "model_b", args)

    questions = read_jsonl(args.questions)
    if args.limit:
        questions = questions[: args.limit]

    rng = random.Random(args.seed)
    answers_rows: list[dict] = []
    pair_rows: list[dict] = []

    print(f"Generating answers for {len(questions)} questions...")
    print(f"  Model 1: {spec_a.display_label()} ({spec_a.resolved_family()})")
    print(f"  Model 2: {spec_b.display_label()} ({spec_b.resolved_family()})")

    for idx, q in enumerate(questions, start=1):
        qid = q["id"]
        qtext = q["question"]
        user_prompt = f"Question: {qtext}"

        ans_1, lat_1 = call_llm(
            spec_a,
            ANSWER_SYSTEM_PROMPT,
            user_prompt,
            temperature=args.temperature,
            json_mode=False,
            max_tokens=args.max_tokens,
        )
        ans_2, lat_2 = call_llm(
            spec_b,
            ANSWER_SYSTEM_PROMPT,
            user_prompt,
            temperature=args.temperature,
            json_mode=False,
            max_tokens=args.max_tokens,
        )

        # Save required flat JSONL: question, model, answer (+ helpful metadata)
        answers_rows.append(
            {
                "question_id": qid,
                "question": qtext,
                "model": spec_a.display_label(),
                "provider": spec_a.provider,
                "family": spec_a.resolved_family(),
                "answer": ans_1,
                "latency_ms": lat_1,
            }
        )
        answers_rows.append(
            {
                "question_id": qid,
                "question": qtext,
                "model": spec_b.display_label(),
                "provider": spec_b.provider,
                "family": spec_b.resolved_family(),
                "answer": ans_2,
                "latency_ms": lat_2,
            }
        )

        # Randomize which model sits in slot A vs B so blind grading isn't predictable
        if rng.random() < 0.5:
            slot_a = (spec_a, ans_1)
            slot_b = (spec_b, ans_2)
        else:
            slot_a = (spec_b, ans_2)
            slot_b = (spec_a, ans_1)

        pair_rows.append(
            {
                "pair_id": qid,
                "question": qtext,
                "topic": q.get("topic", ""),
                "difficulty": q.get("difficulty", ""),
                "key_points": q.get("key_points", []),
                "model_a": slot_a[0].display_label(),
                "model_a_family": slot_a[0].resolved_family(),
                "answer_a": slot_a[1],
                "model_b": slot_b[0].display_label(),
                "model_b_family": slot_b[0].resolved_family(),
                "answer_b": slot_b[1],
            }
        )
        print(f"  [{idx:02d}/{len(questions)}] {qid} done ({lat_1}ms / {lat_2}ms)")

    write_jsonl(args.answers_out, answers_rows)
    write_jsonl(args.pairs_out, pair_rows)
    print(f"\nSaved {len(answers_rows)} answers -> {args.answers_out}")
    print(f"Saved {len(pair_rows)} randomized pairs -> {args.pairs_out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
