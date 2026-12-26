#!/usr/bin/env python3
"""Day 2: Blind human grading CLI (hides model names AND never shows judge verdicts)."""

from __future__ import annotations

import argparse
import random
import sys
from datetime import datetime, timezone
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.io_utils import read_jsonl, write_jsonl


def _wrap_rule(title: str, char: str = "=") -> str:
    line = char * 72
    return f"{line}\n{title}\n{line}"


def main() -> int:
    parser = argparse.ArgumentParser(description="Blindly grade 30 answer pairs using rubric.md.")
    parser.add_argument("--pairs", type=Path, default=PROJECT_ROOT / "data" / "pairs.jsonl")
    parser.add_argument("--out", type=Path, default=PROJECT_ROOT / "data" / "human_grades.jsonl")
    parser.add_argument("--seed", type=int, default=7, help="Presentation shuffle seed.")
    parser.add_argument("--reset", action="store_true", help="Ignore existing grades and start fresh.")
    args = parser.parse_args()

    pairs = read_jsonl(args.pairs)
    existing: dict[str, dict] = {}
    if args.out.exists() and not args.reset:
        for row in read_jsonl(args.out):
            existing[row["pair_id"]] = row

    rng = random.Random(args.seed)
    order = list(pairs)
    rng.shuffle(order)

    print(_wrap_rule("BLIND HUMAN GRADER  (Model names & judge verdicts hidden)"))
    print("Rubric priority: Correctness > Completeness > Clarity (length does NOT earn points).")
    print("Controls:  a = Answer A | b = Answer B | t = tie | s = skip | q = save & quit\n")
    if existing:
        print(f"Resuming: {len(existing)}/{len(pairs)} pairs already graded in {args.out}\n")

    todo = [p for p in order if p["pair_id"] not in existing]
    if not todo:
        print("All pairs are already graded! Run scripts/run_audit.py to measure agreement.")
        return 0

    for idx, pair in enumerate(todo, start=1):
        pid = pair["pair_id"]
        done_count = len(existing)
        print(_wrap_rule(f"[{done_count + 1}/{len(pairs)}] {pid}  |  Topic: {pair.get('topic', '-')} ({pair.get('difficulty', '-')})", "-"))
        print(f"\nQUESTION:\n{pair['question']}\n")
        if pair.get("key_points"):
            print("Key points checklist:")
            for kp in pair["key_points"]:
                print(f"  - {kp}")
            print()

        print("--- ANSWER A ---")
        print(pair["answer_a"].strip())
        print("\n--- ANSWER B ---")
        print(pair["answer_b"].strip())
        print()

        while True:
            raw = input("Winner [a/b/t/s/q]: ").strip().lower()
            if raw == "q":
                write_jsonl(args.out, sorted(existing.values(), key=lambda r: r["pair_id"]))
                print(f"Saved {len(existing)} grades -> {args.out}. Run again to resume.")
                return 0
            if raw == "s":
                print("Skipped.\n")
                break
            if raw in {"a", "b", "t", "tie"}:
                winner = "A" if raw == "a" else ("B" if raw == "b" else "tie")
                note = input("Optional brief note (Enter to skip): ").strip()
                existing[pid] = {
                    "pair_id": pid,
                    "winner": winner,
                    "note": note,
                    "graded_at": datetime.now(timezone.utc).isoformat(),
                }
                write_jsonl(args.out, sorted(existing.values(), key=lambda r: r["pair_id"]))
                print(f"Recorded {pid} -> {winner} ({len(existing)}/{len(pairs)})\n")
                break
            print("Invalid input. Enter a, b, t, s, or q.")

    print(_wrap_rule(f"DONE! Graded {len(existing)}/{len(pairs)} pairs -> {args.out}"))
    print("Next step: python scripts/run_audit.py --config config.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
