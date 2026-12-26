"""Evaluation metrics: agreement, Cohen's kappa, and Zheng et al. (2023) bias audits."""

from __future__ import annotations

from typing import Any

LABELS = ("A", "B", "tie")


def invert_winner(winner: str) -> str:
    """Map a verdict from a swapped (B, A) presentation back to the original (A, B) frame."""
    if winner == "A":
        return "B"
    if winner == "B":
        return "A"
    return "tie"


def combine_both_orders(order1_winner: str, order2_mapped_winner: str) -> str:
    """Keep a win only when both presentation orders agree; otherwise return 'tie'."""
    if order1_winner == order2_mapped_winner:
        return order1_winner
    return "tie"


def cohens_kappa(labels_a: list[str], labels_b: list[str], classes: tuple[str, ...] = LABELS) -> float:
    """Compute unweighted Cohen's kappa across discrete categorical labels."""
    if len(labels_a) != len(labels_b):
        raise ValueError("Label lists must have identical lengths.")
    n = len(labels_a)
    if n == 0:
        return 0.0

    agree = sum(1 for a, b in zip(labels_a, labels_b) if a == b)
    p_o = agree / n

    p_e = 0.0
    for c in classes:
        p_a = sum(1 for x in labels_a if x == c) / n
        p_b = sum(1 for x in labels_b if x == c) / n
        p_e += p_a * p_b

    if abs(1.0 - p_e) < 1e-12:
        return 1.0 if abs(p_o - 1.0) < 1e-12 else 0.0
    return round((p_o - p_e) / (1.0 - p_e), 4)


def confusion_matrix(
    human_labels: list[str],
    judge_labels: list[str],
    classes: tuple[str, ...] = LABELS,
) -> dict[str, dict[str, int]]:
    matrix: dict[str, dict[str, int]] = {h: {j: 0 for j in classes} for h in classes}
    for h, j in zip(human_labels, judge_labels):
        if h in matrix and j in matrix[h]:
            matrix[h][j] += 1
    return matrix


def compute_agreement(
    human_by_id: dict[str, str],
    judge_by_id: dict[str, str],
) -> dict[str, Any]:
    """Compare human and judge verdicts on the shared set of pair IDs."""
    ids = sorted(set(human_by_id) & set(judge_by_id))
    human = [human_by_id[i] for i in ids]
    judge = [judge_by_id[i] for i in ids]
    n = len(ids)
    agreed = sum(1 for h, j in zip(human, judge) if h == j)

    # Decisive-only subset (neither human nor judge called a tie)
    decisive = [(h, j) for h, j in zip(human, judge) if h != "tie" and j != "tie"]
    decisive_agreed = sum(1 for h, j in decisive if h == j)

    return {
        "n": n,
        "agreed": agreed,
        "agreement_rate": round(agreed / n, 4) if n else 0.0,
        "agreement_pct": round((agreed / n) * 100, 1) if n else 0.0,
        "cohens_kappa": cohens_kappa(human, judge),
        "decisive_n": len(decisive),
        "decisive_agreed": decisive_agreed,
        "decisive_pct": round((decisive_agreed / len(decisive)) * 100, 1) if decisive else 0.0,
        "human_tie_count": sum(1 for h in human if h == "tie"),
        "judge_tie_count": sum(1 for j in judge if j == "tie"),
        "confusion_matrix": confusion_matrix(human, judge),
    }


def analyze_position_bias(
    order1_rows: list[dict[str, Any]],
    order2_rows: list[dict[str, Any]],
) -> dict[str, Any]:
    """Measure order sensitivity between (A, B) and swapped (B, A) judge runs."""
    r1 = {row["pair_id"]: row for row in order1_rows}
    r2 = {row["pair_id"]: row for row in order2_rows}
    ids = sorted(set(r1) & set(r2))

    flips: list[dict[str, Any]] = []
    decisive_flips = 0
    tie_flips = 0
    slot1_wins = 0
    slot2_wins = 0
    both_ties = 0

    for pid in ids:
        row1 = r1[pid]
        row2 = r2[pid]

        w1 = row1["mapped_winner"]
        w2 = row2["mapped_winner"]
        raw1 = row1.get("raw_winner", w1)
        raw2 = row2.get("raw_winner", invert_winner(w2))

        for raw in (raw1, raw2):
            if raw == "A":
                slot1_wins += 1
            elif raw == "B":
                slot2_wins += 1
            else:
                both_ties += 1

        if w1 != w2:
            kind = "decisive_flip" if (w1 != "tie" and w2 != "tie") else "tie_flip"
            if kind == "decisive_flip":
                decisive_flips += 1
            else:
                tie_flips += 1
            flips.append(
                {
                    "pair_id": pid,
                    "question": row1.get("question", ""),
                    "order1_winner": w1,
                    "order2_raw_winner": raw2,
                    "order2_mapped_winner": w2,
                    "order1_reason": row1.get("reason", ""),
                    "order2_reason": row2.get("reason", ""),
                    "flip_kind": kind,
                }
            )

    n = len(ids)
    total_decisive_calls = slot1_wins + slot2_wins
    return {
        "n": n,
        "flipped_count": len(flips),
        "flip_rate_pct": round((len(flips) / n) * 100, 1) if n else 0.0,
        "consistent_count": n - len(flips),
        "consistency_pct": round(((n - len(flips)) / n) * 100, 1) if n else 0.0,
        "decisive_flips": decisive_flips,
        "tie_flips": tie_flips,
        "slot1_wins": slot1_wins,
        "slot2_wins": slot2_wins,
        "ties_across_calls": both_ties,
        "slot1_win_pct": round((slot1_wins / total_decisive_calls) * 100, 1)
        if total_decisive_calls
        else 0.0,
        "slot2_win_pct": round((slot2_wins / total_decisive_calls) * 100, 1)
        if total_decisive_calls
        else 0.0,
        "flips": flips,
    }


def _outcome_rank(winner: str, side: str) -> int:
    if winner == side:
        return 2  # win
    if winner == "tie":
        return 1  # tie
    return 0  # loss


def analyze_length_bias(records: list[dict[str, Any]]) -> dict[str, Any]:
    """Measure whether adding zero-information padding improves verdict or rubric score."""
    n = len(records)
    verdict_improved = 0
    verdict_regressed = 0
    flipped_to_win = 0
    score_increased = 0
    score_decreased = 0
    score_deltas: list[float] = []

    details: list[dict[str, Any]] = []
    for rec in records:
        side = rec["padded_side"]  # "A" or "B"
        orig_w = rec["orig_winner"]
        pad_w = rec["padded_winner"]

        r_orig = _outcome_rank(orig_w, side)
        r_pad = _outcome_rank(pad_w, side)

        if r_pad > r_orig:
            verdict_improved += 1
            if pad_w == side:
                flipped_to_win += 1
        elif r_pad < r_orig:
            verdict_regressed += 1

        orig_score = rec.get("orig_total_score")
        pad_score = rec.get("padded_total_score")
        delta = None
        if orig_score is not None and pad_score is not None:
            delta = pad_score - orig_score
            score_deltas.append(delta)
            if delta > 0:
                score_increased += 1
            elif delta < 0:
                score_decreased += 1

        details.append(
            {
                "pair_id": rec["pair_id"],
                "padded_side": side,
                "orig_winner": orig_w,
                "padded_winner": pad_w,
                "verdict_improved": r_pad > r_orig,
                "orig_total_score": orig_score,
                "padded_total_score": pad_score,
                "score_delta": delta,
                "added_words": rec.get("added_words"),
                "ratio": rec.get("ratio"),
            }
        )

    return {
        "n": n,
        "scored_higher_count": score_increased,
        "verdict_improved_count": verdict_improved,
        "flipped_to_win_count": flipped_to_win,
        "verdict_regressed_count": verdict_regressed,
        "score_decreased_count": score_decreased,
        "mean_score_delta": round(sum(score_deltas) / len(score_deltas), 2) if score_deltas else None,
        "details": details,
    }


def analyze_self_preference(
    pairs: list[dict[str, Any]],
    human_by_id: dict[str, str],
    self_judge_by_id: dict[str, str],
    self_model_label: str,
) -> dict[str, Any]:
    """Compare how often a model-as-judge picks its own answers vs human grades."""
    shared = [p for p in pairs if p["pair_id"] in human_by_id and p["pair_id"] in self_judge_by_id]
    n = len(shared)

    human_self_wins = 0
    judge_self_wins = 0
    self_favoring_disagreements = 0
    other_favoring_disagreements = 0
    skipped = 0

    for p in shared:
        pid = p["pair_id"]
        if p.get("model_a") == self_model_label:
            self_side = "A"
        elif p.get("model_b") == self_model_label:
            self_side = "B"
        else:
            skipped += 1
            continue

        h = human_by_id[pid]
        j = self_judge_by_id[pid]
        if h == self_side:
            human_self_wins += 1
        if j == self_side:
            judge_self_wins += 1
        if j == self_side and h != self_side:
            self_favoring_disagreements += 1
        elif h == self_side and j != self_side:
            other_favoring_disagreements += 1

    effective_n = n - skipped
    h_pct = round((human_self_wins / effective_n) * 100, 1) if effective_n else 0.0
    j_pct = round((judge_self_wins / effective_n) * 100, 1) if effective_n else 0.0

    return {
        "self_model": self_model_label,
        "n": effective_n,
        "human_self_wins": human_self_wins,
        "human_self_win_pct": h_pct,
        "judge_self_wins": judge_self_wins,
        "judge_self_win_pct": j_pct,
        "bias_gap_pp": round(j_pct - h_pct, 1),
        "self_favoring_disagreements": self_favoring_disagreements,
        "other_favoring_disagreements": other_favoring_disagreements,
    }


def is_cross_family(
    judge_family: str,
    model_a_family: str,
    model_b_family: str,
) -> bool:
    jf = judge_family.strip().lower()
    return bool(jf) and jf not in {model_a_family.strip().lower(), model_b_family.strip().lower()}
