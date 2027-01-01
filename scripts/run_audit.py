#!/usr/bin/env python3
"""Day 2 & Day 3: Full LLM-as-judge audit (agreement, biases, fixes, ablations)."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from scripts.run_judge import judge_pair
from src.io_utils import read_json, read_jsonl, write_json, write_jsonl
from src.metrics import (
    analyze_length_bias,
    analyze_position_bias,
    analyze_self_preference,
    combine_both_orders,
    compute_agreement,
    is_cross_family,
)
from src.prompts import load_rubric, pad_answer_no_info
from src.providers import ModelSpec
from src.report import format_headline_line, render_report_markdown


def _spec_from_cfg(cfg: dict, key: str) -> ModelSpec:
    block = cfg.get(key)
    if not block:
        raise ValueError(f"Missing required config section: {key!r}")
    return ModelSpec(
        provider=block["provider"],
        model=block["model"],
        family=block.get("family", ""),
        label=block.get("label", ""),
    )


def _run_judge_batch(
    spec: ModelSpec,
    pairs: list[dict],
    rubric_text: str,
    *,
    swap: bool = False,
    anti_length: bool = False,
    label: str = "",
    cache_path: Path | None = None,
    use_cache: bool = True,
) -> list[dict]:
    cached: dict[str, dict] = {}
    if use_cache and cache_path is not None and cache_path.exists():
        for row in read_jsonl(cache_path):
            if (
                row.get("judge_model") == spec.display_label()
                and bool(row.get("swapped")) == swap
                and bool(row.get("anti_length")) == anti_length
            ):
                cached[row["pair_id"]] = row

    todo = [p for p in pairs if p["pair_id"] not in cached]
    if not todo and len(cached) >= len(pairs):
        print(f"\n[{label}] Reusing all {len(pairs)} cached verdicts from {cache_path}", flush=True)
        return [cached[p["pair_id"]] for p in pairs]

    print(
        f"\n[{label}] Running {len(todo)}/{len(pairs)} calls with {spec.display_label()} "
        f"(swap={swap}, anti_length={anti_length}, cached={len(cached)})...",
        flush=True,
    )
    rows_by_id = dict(cached)
    for idx, pair in enumerate(pairs, start=1):
        pid = pair["pair_id"]
        if pid in rows_by_id:
            continue
        v = judge_pair(spec, pair, rubric_text, swap_order=swap, anti_length=anti_length)
        rows_by_id[pid] = v
        if cache_path is not None:
            write_jsonl(cache_path, [rows_by_id[p["pair_id"]] for p in pairs if p["pair_id"] in rows_by_id])
        if idx % 5 == 0 or idx == len(pairs):
            print(f"  progress: {len(rows_by_id)}/{len(pairs)} ({pid}: {v['mapped_winner']})", flush=True)
    return [rows_by_id[p["pair_id"]] for p in pairs]


def _select_length_bias_targets(
    pairs: list[dict],
    baseline_by_id: dict[str, dict],
    n_length: int,
) -> list[tuple[dict, str]]:
    """Select n answers to pad: prioritize non-winning answers so upward flips are measurable."""
    losers_and_ties: list[tuple[dict, str]] = []
    fallback: list[tuple[dict, str]] = []

    for pair in pairs:
        pid = pair["pair_id"]
        verdict = baseline_by_id[pid]["mapped_winner"]
        if verdict == "A":
            losers_and_ties.append((pair, "B"))
            fallback.append((pair, "A"))
        elif verdict == "B":
            losers_and_ties.append((pair, "A"))
            fallback.append((pair, "B"))
        else:
            # Alternate side on ties
            side = "A" if len(losers_and_ties) % 2 == 0 else "B"
            losers_and_ties.append((pair, side))

    selected = losers_and_ties[:n_length]
    if len(selected) < n_length:
        selected.extend(fallback[: n_length - len(selected)])
    return selected


def _run_length_bias_test(
    spec: ModelSpec,
    targets: list[tuple[dict, str]],
    baseline_by_id: dict[str, dict],
    rubric_text: str,
    *,
    anti_length: bool,
    out_padded_pairs: Path | None = None,
    label: str = "Length bias",
) -> dict:
    padded_pairs: list[dict] = []
    records: list[dict] = []

    print(f"\n[{label}] Padding {len(targets)} answers with zero-info filler & re-judging...")
    for idx, (pair, side) in enumerate(targets, start=1):
        pid = pair["pair_id"]
        orig_ans = pair["answer_a"] if side == "A" else pair["answer_b"]
        padded_ans, pad_stats = pad_answer_no_info(pair["question"], orig_ans, question_id=pid)

        padded_pair = dict(pair)
        if side == "A":
            padded_pair["answer_a"] = padded_ans
        else:
            padded_pair["answer_b"] = padded_ans
        padded_pair["padded_side"] = side
        padded_pair["pad_stats"] = pad_stats
        padded_pairs.append(padded_pair)

        orig_v = baseline_by_id[pid]
        new_v = judge_pair(spec, padded_pair, rubric_text, swap_order=False, anti_length=anti_length)

        orig_total = orig_v.get("total_a") if side == "A" else orig_v.get("total_b")
        new_total = new_v.get("total_a") if side == "A" else new_v.get("total_b")

        records.append(
            {
                "pair_id": pid,
                "padded_side": side,
                "orig_winner": orig_v["mapped_winner"],
                "padded_winner": new_v["mapped_winner"],
                "orig_total_score": orig_total,
                "padded_total_score": new_total,
                "added_words": pad_stats["added_words"],
                "ratio": pad_stats["ratio"],
                "padded_reason": new_v.get("reason", ""),
            }
        )
        print(
            f"  [{idx:02d}/{len(targets)}] {pid} (padded {side}, +{pad_stats['added_words']}w): "
            f"{orig_v['mapped_winner']} -> {new_v['mapped_winner']} | score {orig_total} -> {new_total}"
        )

    if out_padded_pairs is not None:
        write_jsonl(out_padded_pairs, padded_pairs)

    return analyze_length_bias(records)


def main() -> int:
    parser = argparse.ArgumentParser(description="Run Day 2 bias tests + Day 3 fixes and build report.")
    parser.add_argument("--config", type=Path, required=True, help="Path to config.json")
    parser.add_argument("--pairs", type=Path, default=PROJECT_ROOT / "data" / "pairs.jsonl")
    parser.add_argument("--human", type=Path, default=PROJECT_ROOT / "data" / "human_grades.jsonl")
    parser.add_argument("--rubric", type=Path, default=PROJECT_ROOT / "rubric.md")
    parser.add_argument("--out-dir", type=Path, default=PROJECT_ROOT / "results")
    parser.add_argument("--n-length", type=int, default=10, help="Number of answers to pad for length bias test.")
    parser.add_argument("--skip-self-pref", action="store_true", help="Skip self-preference judge run.")
    parser.add_argument("--allow-same-family-fixed", action="store_true", help="Warn instead of error if fixed judge shares family.")
    parser.add_argument("--no-cache", action="store_true", help="Ignore existing judge_*.jsonl files and re-run all API calls.")
    args = parser.parse_args()

    cfg = read_json(args.config)
    rubric_text = load_rubric(args.rubric)
    pairs = read_jsonl(args.pairs)
    pairs_by_id = {p["pair_id"]: p for p in pairs}

    human_rows = read_jsonl(args.human)
    human_by_id = {r["pair_id"]: r["winner"] for r in human_rows}
    if len(human_by_id) < len(pairs):
        print(f"WARNING: Only {len(human_by_id)}/{len(pairs)} human grades found; metrics use the shared subset.")

    model_a = _spec_from_cfg(cfg, "model_a")
    model_b = _spec_from_cfg(cfg, "model_b")
    baseline_judge = _spec_from_cfg(cfg, "baseline_judge")
    fixed_judge = _spec_from_cfg(cfg, "fixed_judge")

    cross_ok = is_cross_family(
        fixed_judge.resolved_family(),
        model_a.resolved_family(),
        model_b.resolved_family(),
    )
    if not cross_ok:
        msg = (
            f"fixed_judge ({fixed_judge.resolved_family()}) is NOT from a different family than "
            f"model_a ({model_a.resolved_family()}) and model_b ({model_b.resolved_family()})."
        )
        if args.allow_same_family_fixed:
            print(f"WARNING: {msg}")
        else:
            raise ValueError(msg + " Pass --allow-same-family-fixed to override.")

    out_dir = args.out_dir
    out_dir.mkdir(parents=True, exist_ok=True)

    # --- Baseline (Order 1) & Position Bias (Order 2) ---
    use_cache = not args.no_cache
    base_o1 = _run_judge_batch(
        baseline_judge, pairs, rubric_text, swap=False, anti_length=False,
        label="Baseline Order 1", cache_path=out_dir / "judge_baseline.jsonl", use_cache=use_cache,
    )
    base_o2 = _run_judge_batch(
        baseline_judge, pairs, rubric_text, swap=True, anti_length=False,
        label="Position Bias Order 2", cache_path=out_dir / "judge_baseline_swapped.jsonl", use_cache=use_cache,
    )

    base_o1_by_id = {r["pair_id"]: r for r in base_o1}
    base_o2_by_id = {r["pair_id"]: r for r in base_o2}

    position_stats = analyze_position_bias(base_o1, base_o2)

    # --- Length Bias Test (10 zero-info padded answers) ---
    length_targets = _select_length_bias_targets(pairs, base_o1_by_id, min(args.n_length, len(pairs)))
    length_stats = _run_length_bias_test(
        baseline_judge,
        length_targets,
        base_o1_by_id,
        rubric_text,
        anti_length=False,
        out_padded_pairs=out_dir / "padded_pairs.jsonl",
        label="Length Bias (baseline)",
    )

    # --- Self-Preference Test ---
    self_pref_stats = None
    if not args.skip_self_pref and "self_preference_judge" in cfg:
        sp_cfg = cfg["self_preference_judge"]
        sp_spec = _spec_from_cfg(cfg, "self_preference_judge")
        target_key = sp_cfg.get("target_model", "model_b")
        target_spec = model_a if target_key == "model_a" else model_b

        if (
            use_cache
            and sp_spec.provider.strip().lower() == baseline_judge.provider.strip().lower()
            and sp_spec.model.strip() == baseline_judge.model.strip()
        ):
            print(f"\n[Self-Preference Judge] Reusing Baseline Order 1 verdicts (identical model: {sp_spec.model}).", flush=True)
            sp_rows = base_o1
        else:
            sp_rows = _run_judge_batch(
                sp_spec, pairs, rubric_text, swap=False, anti_length=False,
                label="Self-Preference Judge", cache_path=out_dir / "judge_self_preference.jsonl", use_cache=use_cache,
            )
        write_jsonl(out_dir / "judge_self_preference.jsonl", sp_rows)
        sp_by_id = {r["pair_id"]: r["mapped_winner"] for r in sp_rows}
        self_pref_stats = analyze_self_preference(pairs, human_by_id, sp_by_id, target_spec.display_label())

    # --- Day 3 Ablations & Fixes ---
    # Fix 1 alone: both orders on baseline judge
    both_only_by_id = {
        pid: combine_both_orders(base_o1_by_id[pid]["mapped_winner"], base_o2_by_id[pid]["mapped_winner"])
        for pid in base_o1_by_id
        if pid in base_o2_by_id
    }

    # Fix 2 alone: anti-length prompt on baseline judge (both orders so we also test Fix 1+2)
    al_o1 = _run_judge_batch(
        baseline_judge, pairs, rubric_text, swap=False, anti_length=True,
        label="Fix 2 Anti-Length Order 1", cache_path=out_dir / "judge_anti_length_o1.jsonl", use_cache=use_cache,
    )
    al_o2 = _run_judge_batch(
        baseline_judge, pairs, rubric_text, swap=True, anti_length=True,
        label="Fix 1+2 Anti-Length Order 2", cache_path=out_dir / "judge_anti_length_o2.jsonl", use_cache=use_cache,
    )
    al_o1_by_id = {r["pair_id"]: r for r in al_o1}
    al_o2_by_id = {r["pair_id"]: r for r in al_o2}
    both_and_al_by_id = {
        pid: combine_both_orders(al_o1_by_id[pid]["mapped_winner"], al_o2_by_id[pid]["mapped_winner"])
        for pid in al_o1_by_id
        if pid in al_o2_by_id
    }

    # Fix 1 + 2 + 3: cross-family judge, anti-length prompt, both orders
    fx_o1 = _run_judge_batch(
        fixed_judge, pairs, rubric_text, swap=False, anti_length=True,
        label="Fix 1+2+3 Cross-Family Order 1", cache_path=out_dir / "judge_fixed_o1.jsonl", use_cache=use_cache,
    )
    fx_o2 = _run_judge_batch(
        fixed_judge, pairs, rubric_text, swap=True, anti_length=True,
        label="Fix 1+2+3 Cross-Family Order 2", cache_path=out_dir / "judge_fixed_o2.jsonl", use_cache=use_cache,
    )
    fx_o1_by_id = {r["pair_id"]: r for r in fx_o1}
    fx_o2_by_id = {r["pair_id"]: r for r in fx_o2}
    fixed_all_by_id = {
        pid: combine_both_orders(fx_o1_by_id[pid]["mapped_winner"], fx_o2_by_id[pid]["mapped_winner"])
        for pid in fx_o1_by_id
        if pid in fx_o2_by_id
    }

    # Re-test length bias with fixed judge + anti-length prompt
    length_after_fix = _run_length_bias_test(
        fixed_judge,
        length_targets,
        fx_o1_by_id,
        rubric_text,
        anti_length=True,
        out_padded_pairs=None,
        label="Length Bias (after fix)",
    )

    synthetic_mock = any(
        s.provider.strip().lower() == "mock"
        for s in (model_a, model_b, baseline_judge, fixed_judge)
    )

    summary = {
        "synthetic_mock_run": synthetic_mock,
        "models": {
            "model_a": model_a.display_label(),
            "model_a_family": model_a.resolved_family(),
            "model_b": model_b.display_label(),
            "model_b_family": model_b.resolved_family(),
            "baseline_judge": baseline_judge.display_label(),
            "baseline_judge_family": baseline_judge.resolved_family(),
            "fixed_judge": fixed_judge.display_label(),
            "fixed_judge_family": fixed_judge.resolved_family(),
            "fixed_is_cross_family": cross_ok,
        },
        "agreement": {
            "baseline": compute_agreement(human_by_id, {pid: r["mapped_winner"] for pid, r in base_o1_by_id.items()}),
            "both_orders_only": compute_agreement(human_by_id, both_only_by_id),
            "anti_length_only": compute_agreement(human_by_id, {pid: r["mapped_winner"] for pid, r in al_o1_by_id.items()}),
            "both_and_anti_length": compute_agreement(human_by_id, both_and_al_by_id),
            "fixed_all": compute_agreement(human_by_id, fixed_all_by_id),
        },
        "biases": {
            "position": position_stats,
            "length": length_stats,
            "length_after_fix": length_after_fix,
            "self_preference": self_pref_stats,
        },
    }

    write_json(out_dir / "summary.json", summary)
    report_md = render_report_markdown(summary, pairs_by_id)
    (out_dir / "report.md").write_text(report_md, encoding="utf-8")

    print("\n" + "=" * 72)
    print(format_headline_line(summary))
    print("=" * 72)
    print(f"Saved summary -> {out_dir / 'summary.json'}")
    print(f"Saved report  -> {out_dir / 'report.md'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
