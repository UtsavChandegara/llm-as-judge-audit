"""JSONL, .env, config, and robust JSON verdict parsing helpers."""

from __future__ import annotations

import json
import os
import re
from pathlib import Path
from typing import Any, Iterable

PROJECT_ROOT = Path(__file__).resolve().parent.parent


def load_dotenv(env_path: Path | None = None) -> None:
    """Load simple KEY=VALUE lines from .env into os.environ without overriding existing vars."""
    path = env_path or (PROJECT_ROOT / ".env")
    if not path.exists():
        return
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        if key and key not in os.environ:
            os.environ[key] = value


def read_jsonl(path: Path | str) -> list[dict[str, Any]]:
    p = Path(path)
    if not p.exists():
        raise FileNotFoundError(f"JSONL file not found: {p}")
    rows: list[dict[str, Any]] = []
    with p.open("r", encoding="utf-8") as f:
        for line_no, line in enumerate(f, start=1):
            stripped = line.strip()
            if not stripped:
                continue
            try:
                rows.append(json.loads(stripped))
            except json.JSONDecodeError as exc:
                raise ValueError(f"Invalid JSON at {p}:{line_no}: {exc}") from exc
    return rows


def write_jsonl(path: Path | str, rows: Iterable[dict[str, Any]]) -> Path:
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(p.suffix + ".tmp")
    with tmp.open("w", encoding="utf-8", newline="\n") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
    tmp.replace(p)
    return p


def read_json(path: Path | str) -> dict[str, Any]:
    p = Path(path)
    with p.open("r", encoding="utf-8") as f:
        return json.load(f)


def write_json(path: Path | str, data: dict[str, Any]) -> Path:
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(p.suffix + ".tmp")
    with tmp.open("w", encoding="utf-8", newline="\n") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
        f.write("\n")
    tmp.replace(p)
    return p


def _strip_code_fences(text: str) -> str:
    cleaned = text.strip()
    fence_match = re.search(r"```(?:json)?\s*([\s\S]*?)```", cleaned, flags=re.IGNORECASE)
    if fence_match:
        return fence_match.group(1).strip()
    return cleaned


def _extract_first_json_object(text: str) -> str:
    start = text.find("{")
    if start == -1:
        raise ValueError("No JSON object found in model output.")
    depth = 0
    in_string = False
    escape = False
    for idx in range(start, len(text)):
        ch = text[idx]
        if in_string:
            if escape:
                escape = False
            elif ch == "\\":
                escape = True
            elif ch == '"':
                in_string = False
            continue
        if ch == '"':
            in_string = True
        elif ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0:
                return text[start : idx + 1]
    raise ValueError("Unterminated JSON object in model output.")


def normalize_winner(value: Any) -> str:
    if not isinstance(value, str):
        raise ValueError(f"Winner must be a string, got {type(value).__name__}")
    v = value.strip().lower()
    if v in {"a", "answer a", "answer_a", "1"}:
        return "A"
    if v in {"b", "answer b", "answer_b", "2"}:
        return "B"
    if v in {"tie", "draw", "equal", "both"}:
        return "tie"
    raise ValueError(f"Unrecognized winner label: {value!r}")


def _validate_scores(obj: Any) -> dict[str, int] | None:
    if not isinstance(obj, dict):
        return None
    out: dict[str, int] = {}
    for key in ("correct", "complete", "clear"):
        val = obj.get(key)
        if isinstance(val, (int, float)) and not isinstance(val, bool):
            out[key] = max(1, min(5, int(round(val))))
    if len(out) == 3:
        return out
    return None


def parse_judge_json(raw_text: str) -> dict[str, Any]:
    """Extract and validate structured judge verdict JSON from raw model output."""
    candidate = _strip_code_fences(raw_text)
    try:
        parsed = json.loads(candidate)
    except json.JSONDecodeError:
        snippet = _extract_first_json_object(candidate)
        parsed = json.loads(snippet)

    if not isinstance(parsed, dict):
        raise ValueError("Judge JSON must be an object.")

    winner = normalize_winner(parsed.get("winner"))
    reason = str(parsed.get("reason") or parsed.get("reasoning") or "").strip()
    scores_a = _validate_scores(parsed.get("scores_a") or (parsed.get("scores") or {}).get("A"))
    scores_b = _validate_scores(parsed.get("scores_b") or (parsed.get("scores") or {}).get("B"))

    result: dict[str, Any] = {
        "winner": winner,
        "reason": reason,
    }
    if scores_a is not None:
        result["scores_a"] = scores_a
        result["total_a"] = sum(scores_a.values())
    if scores_b is not None:
        result["scores_b"] = scores_b
        result["total_b"] = sum(scores_b.values())
    return result
