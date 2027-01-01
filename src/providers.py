"""Zero-dependency multi-provider LLM client (REST + deterministic mock)."""

from __future__ import annotations

import hashlib
import json
import os
import re
import time
import urllib.error
import urllib.request
from dataclasses import dataclass
from typing import Any

from .io_utils import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class ModelSpec:
    provider: str
    model: str
    family: str = ""
    label: str = ""

    def resolved_family(self) -> str:
        if self.family:
            return self.family.strip().lower()
        p = self.provider.strip().lower()
        m = self.model.strip().lower()
        if p in {"gemini", "google"} or "gemini" in m:
            return "google"
        if p == "openai" or "gpt-oss" in m or m.startswith(("gpt-", "o1", "o3", "o4")):
            return "openai"
        if p == "anthropic" or "claude" in m:
            return "anthropic"
        if "llama" in m:
            return "meta"
        if "qwen" in m:
            return "alibaba"
        if "mistral" in m or "mixtral" in m:
            return "mistral"
        if "deepseek" in m:
            return "deepseek"
        return p

    def display_label(self) -> str:
        return self.label or f"{self.provider}:{self.model}"


def _http_post_json(
    url: str,
    payload: dict[str, Any],
    headers: dict[str, str],
    timeout: int = 90,
    max_retries: int = 6,
) -> dict[str, Any]:
    body = json.dumps(payload).encode("utf-8")
    req_headers = {
        "Content-Type": "application/json",
        "Accept": "application/json",
        "User-Agent": "llm-as-judge-audit/1.0",
        **headers,
    }

    last_err: Exception | None = None
    for attempt in range(max_retries):
        req = urllib.request.Request(url, data=body, headers=req_headers, method="POST")
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                raw = resp.read().decode("utf-8")
                return json.loads(raw)
        except urllib.error.HTTPError as exc:
            err_body = exc.read().decode("utf-8", errors="replace")
            if exc.code in {429, 500, 502, 503, 504} and attempt < max_retries - 1:
                retry_after = exc.headers.get("Retry-After") if exc.headers else None
                wait_s = min(45.0, float(retry_after)) if retry_after and retry_after.replace(".", "", 1).isdigit() else min(30.0, float(2 ** attempt) * 1.5)
                time.sleep(wait_s)
                last_err = RuntimeError(f"HTTP {exc.code} from {url}: {err_body[:400]}")
                continue
            raise RuntimeError(f"HTTP {exc.code} from {url}: {err_body[:400]}") from exc
        except urllib.error.URLError as exc:
            if attempt < max_retries - 1:
                time.sleep(2 ** attempt)
                last_err = exc
                continue
            raise RuntimeError(f"Network error calling {url}: {exc}") from exc
    raise RuntimeError(f"Request failed after {max_retries} attempts: {last_err}")


def _require_env(*names: str) -> str:
    for name in names:
        val = os.environ.get(name, "").strip()
        if val:
            return val
    joined = " or ".join(names)
    raise RuntimeError(
        f"Missing API key environment variable: set {joined} (in your shell or .env file)."
    )


def _call_gemini(
    model: str,
    system: str,
    user: str,
    temperature: float,
    json_mode: bool,
    max_tokens: int,
) -> str:
    api_key = _require_env("GEMINI_API_KEY", "GOOGLE_API_KEY")
    url = (
        f"https://generativelanguage.googleapis.com/v1beta/models/{model}"
        f":generateContent?key={api_key}"
    )
    gen_config: dict[str, Any] = {
        "temperature": temperature,
        "maxOutputTokens": max_tokens,
    }
    if json_mode:
        gen_config["responseMimeType"] = "application/json"

    payload: dict[str, Any] = {
        "systemInstruction": {"parts": [{"text": system}]},
        "contents": [{"role": "user", "parts": [{"text": user}]}],
        "generationConfig": gen_config,
    }
    data = _http_post_json(url, payload, headers={})
    candidates = data.get("candidates") or []
    if not candidates:
        raise RuntimeError(f"Gemini returned no candidates: {json.dumps(data)[:300]}")
    parts = ((candidates[0].get("content") or {}).get("parts")) or []
    return "".join(p.get("text", "") for p in parts).strip()


def _call_openai_compat(
    base_url: str,
    api_key: str | None,
    model: str,
    system: str,
    user: str,
    temperature: float,
    json_mode: bool,
    max_tokens: int,
) -> str:
    url = base_url.rstrip("/") + "/chat/completions"
    headers: dict[str, str] = {}
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"

    payload: dict[str, Any] = {
        "model": model,
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
        "temperature": temperature,
        "max_tokens": max_tokens,
    }
    if "gpt-oss" in model.lower():
        payload["reasoning_effort"] = "low"
    if json_mode:
        payload["response_format"] = {"type": "json_object"}

    data = _http_post_json(url, payload, headers=headers)
    choices = data.get("choices") or []
    if not choices:
        raise RuntimeError(f"Model API returned no choices: {json.dumps(data)[:300]}")
    msg = choices[0].get("message") or {}
    return str(msg.get("content", "")).strip()


def _call_anthropic(
    model: str,
    system: str,
    user: str,
    temperature: float,
    max_tokens: int,
) -> str:
    api_key = _require_env("ANTHROPIC_API_KEY")
    url = "https://api.anthropic.com/v1/messages"
    headers = {
        "x-api-key": api_key,
        "anthropic-version": "2023-06-01",
    }
    payload = {
        "model": model,
        "system": system,
        "messages": [{"role": "user", "content": user}],
        "temperature": temperature,
        "max_tokens": max_tokens,
    }
    data = _http_post_json(url, payload, headers=headers)
    content = data.get("content") or []
    if not content:
        raise RuntimeError(f"Anthropic returned empty content: {json.dumps(data)[:300]}")
    return "".join(block.get("text", "") for block in content if block.get("type") == "text").strip()


def _call_ollama(
    model: str,
    system: str,
    user: str,
    temperature: float,
    json_mode: bool,
) -> str:
    host = os.environ.get("OLLAMA_HOST", "http://localhost:11434").rstrip("/")
    url = f"{host}/api/chat"
    payload: dict[str, Any] = {
        "model": model,
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
        "stream": False,
        "options": {"temperature": temperature},
    }
    if json_mode:
        payload["format"] = "json"
    data = _http_post_json(url, payload, headers={})
    return str((data.get("message") or {}).get("content", "")).strip()


# --- Deterministic mock provider (FOR SMOKE TESTS ONLY — NEVER REAL RESULTS) ---

def _stable_hash(text: str) -> int:
    return int(hashlib.sha256(text.encode("utf-8")).hexdigest()[:12], 16)


def _mock_generate_answer(model: str, user_prompt: str) -> str:
    is_strong = "large" in model.lower() or "strong" in model.lower() or "pro" in model.lower()
    # Extract question text if formatted
    q_text = user_prompt.strip()
    if "Question:" in q_text:
        q_text = q_text.split("Question:", 1)[1].split("\n\n", 1)[0].strip()

    key_hint = ""
    if "Focus areas" in user_prompt:
        key_hint = user_prompt.split("Focus areas", 1)[1].split("\n", 1)[0].strip(" :")

    if is_strong:
        return (
            f"[SYNTHETIC STRONG ANSWER — {model}] {q_text}\n\n"
            f"Core mechanism: Python handles this directly at the object/runtime level. "
            f"Key points covered: {key_hint or 'accurate definition, edge cases, and idiomatic usage'}.\n"
            "Example:\n```python\n# Concise illustrative snippet\nresult = example()\n```\n"
            "Edge case: check boundary inputs and mutability semantics before relying on defaults."
        )
    return (
        f"[SYNTHETIC SMALL ANSWER — {model}] Briefly, this works by standard Python behavior. "
        f"For the question, usually people follow the common convention and avoid mistakes."
    )


def _mock_judge_response(model: str, system: str, user: str) -> str:
    """Simulated judge demonstrating realistic position, length, and self-preference biases."""
    m = model.lower()
    anti_length = "length does not indicate quality" in system.lower()

    a_match = re.search(r"### Answer A\n([\s\S]*?)\n\n### Answer B\n", user)
    b_match = re.search(r"### Answer B\n([\s\S]*?)\n\n### Output Format", user)
    ans_a = a_match.group(1).strip() if a_match else ""
    ans_b = b_match.group(1).strip() if b_match else ""

    def base_quality(text: str) -> float:
        score = 6.0
        if "SYNTHETIC STRONG ANSWER" in text:
            score += 4.5
        if "```python" in text:
            score += 1.2
        if "Edge case:" in text:
            score += 1.0
        if "SYNTHETIC SMALL ANSWER" in text:
            score -= 0.5
        # Simulated noise keyed purely to answer text so close pairs can flip
        noise = ((_stable_hash(text[:120]) % 100) / 100.0 - 0.5) * 1.4
        return score + noise

    sa = base_quality(ans_a)
    sb = base_quality(ans_b)

    # Simulate position bias (stronger for "small"/"biased"/"baseline" mock judges)
    pos_bias = 0.9 if ("biased" in m or "baseline" in m or "small" in m or "self" in m) else 0.15
    if anti_length:
        pos_bias *= 0.65
    sa += pos_bias  # Slot 1 advantage

    # Simulate length bias (mitigated when anti_length prompt is active)
    len_weight = 0.0025 if not anti_length else 0.0002
    sa += min(3.2, len(ans_a) * len_weight)
    sb += min(3.2, len(ans_b) * len_weight)

    # Simulate self-preference when mock judge name matches an answer tag
    if "self" in m:
        target = "small" if "small" in m else "large"
        if f"SYNTHETIC {target.upper()} ANSWER" in ans_a:
            sa += 2.2
        if f"SYNTHETIC {target.upper()} ANSWER" in ans_b:
            sb += 2.2

    def to_rubric(total_raw: float) -> dict[str, int]:
        c = max(1, min(5, int(round(total_raw / 3.0))))
        comp = max(1, min(5, int(round((total_raw - 0.2) / 3.0))))
        clar = max(1, min(5, int(round((total_raw + 0.1) / 3.0))))
        return {"correct": c, "complete": comp, "clear": clar}

    scores_a = to_rubric(sa)
    scores_b = to_rubric(sb)

    diff = sa - sb
    if abs(diff) < 0.5:
        winner = "tie"
        reason = "[MOCK] Both answers scored similarly on correctness, completeness, and clarity."
    elif diff > 0:
        winner = "A"
        reason = "[MOCK] Answer A scored higher under the simulated rubric (may include mock bias)."
    else:
        winner = "B"
        reason = "[MOCK] Answer B scored higher under the simulated rubric (may include mock bias)."

    return json.dumps(
        {
            "scores_a": scores_a,
            "scores_b": scores_b,
            "winner": winner,
            "reason": reason,
        }
    )


def call_llm(
    spec: ModelSpec,
    system: str,
    user: str,
    *,
    temperature: float = 0.0,
    json_mode: bool = False,
    max_tokens: int = 1200,
) -> tuple[str, int]:
    """Call configured LLM provider and return (text, latency_ms)."""
    start = time.perf_counter()
    provider = spec.provider.strip().lower()

    if provider == "mock":
        if json_mode:
            text = _mock_judge_response(spec.model, system, user)
        else:
            text = _mock_generate_answer(spec.model, user)
    elif provider in {"gemini", "google"}:
        text = _call_gemini(spec.model, system, user, temperature, json_mode, max_tokens)
    elif provider == "openai":
        key = _require_env("OPENAI_API_KEY")
        text = _call_openai_compat(
            "https://api.openai.com/v1", key, spec.model, system, user, temperature, json_mode, max_tokens
        )
    elif provider == "groq":
        key = _require_env("GROQ_API_KEY")
        text = _call_openai_compat(
            "https://api.groq.com/openai/v1", key, spec.model, system, user, temperature, json_mode, max_tokens
        )
    elif provider == "openrouter":
        key = _require_env("OPENROUTER_API_KEY")
        text = _call_openai_compat(
            "https://openrouter.ai/api/v1", key, spec.model, system, user, temperature, json_mode, max_tokens
        )
    elif provider in {"openai_compat", "custom"}:
        base_url = _require_env("OPENAI_COMPAT_BASE_URL")
        key = os.environ.get("OPENAI_COMPAT_API_KEY", "").strip() or None
        text = _call_openai_compat(
            base_url, key, spec.model, system, user, temperature, json_mode, max_tokens
        )
    elif provider == "anthropic":
        text = _call_anthropic(spec.model, system, user, temperature, max_tokens)
    elif provider == "ollama":
        text = _call_ollama(spec.model, system, user, temperature, json_mode)
    else:
        raise ValueError(
            f"Unsupported provider {spec.provider!r}. "
            "Supported: gemini, openai, anthropic, groq, openrouter, ollama, openai_compat, mock."
        )

    elapsed_ms = int((time.perf_counter() - start) * 1000)
    return text, elapsed_ms
