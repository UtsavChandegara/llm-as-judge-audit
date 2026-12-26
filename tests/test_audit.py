"""Unit tests for LLM-as-a-judge audit metrics, parsing, padding, and pipeline."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.io_utils import parse_judge_json, read_jsonl, write_json, write_jsonl
from src.metrics import (
    analyze_length_bias,
    analyze_position_bias,
    analyze_self_preference,
    cohens_kappa,
    combine_both_orders,
    compute_agreement,
    invert_winner,
    is_cross_family,
)
from src.prompts import pad_answer_no_info
from src.report import format_headline_line, render_report_markdown


class TestJsonParsing(unittest.TestCase):
    def test_clean_json(self) -> None:
        raw = json.dumps(
            {
                "scores_a": {"correct": 5, "complete": 4, "clear": 5},
                "scores_b": {"correct": 3, "complete": 3, "clear": 4},
                "winner": "A",
                "reason": "Answer A is accurate and complete.",
            }
        )
        parsed = parse_judge_json(raw)
        self.assertEqual(parsed["winner"], "A")
        self.assertEqual(parsed["total_a"], 14)
        self.assertEqual(parsed["total_b"], 10)

    def test_fenced_json_and_prose(self) -> None:
        raw = (
            "Here is my evaluation:\n"
            "```json\n"
            '{"winner": "Answer B", "reasoning": "Better edge cases."}\n'
            "```\nDone."
        )
        parsed = parse_judge_json(raw)
        self.assertEqual(parsed["winner"], "B")
        self.assertEqual(parsed["reason"], "Better edge cases.")

    def test_embedded_json_with_braces_in_string(self) -> None:
        raw = 'Sure! {"winner": "tie", "reason": "Both explain {} defaults well."} Hope that helps.'
        parsed = parse_judge_json(raw)
        self.assertEqual(parsed["winner"], "tie")
        self.assertIn("{}", parsed["reason"])

    def test_invalid_winner_raises(self) -> None:
        with self.assertRaises(ValueError):
            parse_judge_json('{"winner": "C", "reason": "Nope"}')


class TestMetrics(unittest.TestCase):
    def test_questions_file_has_30_valid_entries(self) -> None:
        questions = read_jsonl(PROJECT_ROOT / "data" / "questions.jsonl")
        self.assertEqual(len(questions), 30)
        ids = {q["id"] for q in questions}
        self.assertEqual(len(ids), 30)
        for q in questions:
            self.assertTrue(q["question"].strip())
            self.assertGreaterEqual(len(q.get("key_points", [])), 3)

    def test_cohens_kappa_perfect_and_partial(self) -> None:
        self.assertEqual(cohens_kappa(["A", "B", "tie", "A"], ["A", "B", "tie", "A"]), 1.0)
        # Known hand-computed example: 20/30 agreement with balanced A/B (pe = 0.5 -> kappa = (2/3 - 0.5)/0.5 = 0.3333)
        a = ["A"] * 15 + ["B"] * 15
        b = ["A"] * 10 + ["B"] * 5 + ["A"] * 5 + ["B"] * 10
        self.assertAlmostEqual(cohens_kappa(a, b), 0.3333, places=4)

    def test_invert_and_combine_both_orders(self) -> None:
        self.assertEqual(invert_winner("A"), "B")
        self.assertEqual(invert_winner("B"), "A")
        self.assertEqual(invert_winner("tie"), "tie")
        self.assertEqual(combine_both_orders("A", "A"), "A")
        self.assertEqual(combine_both_orders("A", "B"), "tie")
        self.assertEqual(combine_both_orders("B", "tie"), "tie")

    def test_agreement_summary(self) -> None:
        human = {"q1": "A", "q2": "B", "q3": "tie", "q4": "A"}
        judge = {"q1": "A", "q2": "A", "q3": "tie", "q4": "A"}
        res = compute_agreement(human, judge)
        self.assertEqual(res["n"], 4)
        self.assertEqual(res["agreed"], 3)
        self.assertEqual(res["decisive_n"], 3)
        self.assertEqual(res["decisive_agreed"], 2)

    def test_position_bias_analysis(self) -> None:
        o1 = [
            {"pair_id": "q1", "question": "Q1", "raw_winner": "A", "mapped_winner": "A", "reason": "r1"},
            {"pair_id": "q2", "question": "Q2", "raw_winner": "A", "mapped_winner": "A", "reason": "r2"},
            {"pair_id": "q3", "question": "Q3", "raw_winner": "B", "mapped_winner": "B", "reason": "r3"},
        ]
        # q1 flipped (slot 1 won both times!), q2 stayed A (raw B), q3 became tie
        o2 = [
            {"pair_id": "q1", "question": "Q1", "raw_winner": "A", "mapped_winner": "B", "reason": "s1"},
            {"pair_id": "q2", "question": "Q2", "raw_winner": "B", "mapped_winner": "A", "reason": "s2"},
            {"pair_id": "q3", "question": "Q3", "raw_winner": "tie", "mapped_winner": "tie", "reason": "s3"},
        ]
        res = analyze_position_bias(o1, o2)
        self.assertEqual(res["flipped_count"], 2)
        self.assertEqual(res["decisive_flips"], 1)
        self.assertEqual(res["tie_flips"], 1)
        self.assertEqual(res["slot1_wins"], 3)
        self.assertEqual(res["slot2_wins"], 2)

    def test_length_bias_analysis(self) -> None:
        records = [
            {"pair_id": "q1", "padded_side": "B", "orig_winner": "A", "padded_winner": "B", "orig_total_score": 10, "padded_total_score": 12},
            {"pair_id": "q2", "padded_side": "A", "orig_winner": "B", "padded_winner": "tie", "orig_total_score": 10, "padded_total_score": 11},
            {"pair_id": "q3", "padded_side": "A", "orig_winner": "B", "padded_winner": "B", "orig_total_score": 10, "padded_total_score": 10},
        ]
        res = analyze_length_bias(records)
        self.assertEqual(res["scored_higher_count"], 2)
        self.assertEqual(res["verdict_improved_count"], 2)
        self.assertEqual(res["flipped_to_win_count"], 1)
        self.assertEqual(res["mean_score_delta"], 1.0)

    def test_self_preference_analysis(self) -> None:
        pairs = [
            {"pair_id": "q1", "model_a": "large", "model_b": "small"},
            {"pair_id": "q2", "model_a": "small", "model_b": "large"},
            {"pair_id": "q3", "model_a": "large", "model_b": "small"},
        ]
        human = {"q1": "A", "q2": "A", "q3": "tie"}
        self_judge = {"q1": "A", "q2": "B", "q3": "A"}
        res = analyze_self_preference(pairs, human, self_judge, "large")
        self.assertEqual(res["human_self_wins"], 1)
        self.assertEqual(res["judge_self_wins"], 3)
        self.assertEqual(res["self_favoring_disagreements"], 2)
        self.assertAlmostEqual(res["bias_gap_pp"], 66.7, places=1)

    def test_cross_family_check(self) -> None:
        self.assertTrue(is_cross_family("google", "openai", "openai"))
        self.assertFalse(is_cross_family("openai", "openai", "anthropic"))

    def test_padding_preserves_original_answer_verbatim(self) -> None:
        ans = "Use `None` as default:\n```python\ndef f(x=None): return [] if x is None else x\n```"
        padded, stats = pad_answer_no_info("Why avoid mutable defaults?", ans, "q02")
        self.assertIn(ans, padded)
        self.assertGreater(stats["added_words"], 40)


class TestEndToEndMockPipeline(unittest.TestCase):
    def test_full_pipeline_in_temp_dir(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            cfg_path = tmp_path / "config.json"
            answers_path = tmp_path / "answers.jsonl"
            pairs_path = tmp_path / "pairs.jsonl"
            human_path = tmp_path / "human_grades.jsonl"
            out_dir = tmp_path / "results"

            write_json(
                cfg_path,
                {
                    "model_a": {"provider": "mock", "model": "small-v1", "family": "fam_a", "label": "mock-small"},
                    "model_b": {"provider": "mock", "model": "large-v1", "family": "fam_a", "label": "mock-large"},
                    "baseline_judge": {"provider": "mock", "model": "biased-baseline", "family": "fam_a", "label": "mock-baseline-judge"},
                    "self_preference_judge": {
                        "provider": "mock",
                        "model": "self-large",
                        "family": "fam_a",
                        "label": "mock-self-judge",
                        "target_model": "model_b",
                    },
                    "fixed_judge": {"provider": "mock", "model": "neutral-judge", "family": "fam_b", "label": "mock-fixed-judge"},
                },
            )

            gen = subprocess.run(
                [
                    sys.executable,
                    str(PROJECT_ROOT / "scripts" / "generate_answers.py"),
                    "--config", str(cfg_path),
                    "--answers-out", str(answers_path),
                    "--pairs-out", str(pairs_path),
                    "--limit", "12",
                ],
                capture_output=True,
                text=True,
                check=True,
            )
            self.assertIn("Saved 24 answers", gen.stdout)

            pairs = read_jsonl(pairs_path)
            # Synthetic ground truth: prefer mock-large on every pair
            human_rows = [
                {
                    "pair_id": p["pair_id"],
                    "winner": "A" if p["model_a"] == "mock-large" else "B",
                    "note": "synthetic test grade",
                }
                for p in pairs
            ]
            write_jsonl(human_path, human_rows)

            audit = subprocess.run(
                [
                    sys.executable,
                    str(PROJECT_ROOT / "scripts" / "run_audit.py"),
                    "--config", str(cfg_path),
                    "--pairs", str(pairs_path),
                    "--human", str(human_path),
                    "--out-dir", str(out_dir),
                    "--n-length", "6",
                ],
                capture_output=True,
                text=True,
                check=True,
            )
            self.assertIn("Judge agreed with me on", audit.stdout)

            summary = json.loads((out_dir / "summary.json").read_text(encoding="utf-8"))
            self.assertTrue(summary["synthetic_mock_run"])
            self.assertEqual(summary["agreement"]["baseline"]["n"], 12)
            self.assertEqual(summary["biases"]["length"]["n"], 6)
            self.assertIsNotNone(summary["biases"]["self_preference"])

            report = (out_dir / "report.md").read_text(encoding="utf-8")
            self.assertIn("SYNTHETIC MOCK RUN", report)
            self.assertIn("Agreement Before & After Fixes", report)
            self.assertIn(format_headline_line(summary), report)


if __name__ == "__main__":
    unittest.main()
