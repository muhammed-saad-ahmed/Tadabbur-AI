from __future__ import annotations

import os
import re
from pathlib import Path
from typing import Any

import streamlit as st
from dotenv import load_dotenv
from groq import Groq

from .prompts import build_system_prompt
from .response_parser import parse_response

PROJECT_ROOT = Path(__file__).resolve().parents[1]
load_dotenv(PROJECT_ROOT / ".env", override=False)
MODEL = os.getenv("TADABBUR_MODEL", "qwen/qwen3.8-27b")
MAX_HISTORY_MESSAGES = 6
FALLBACK_MODEL = "openai/gpt-oss-120b"  # text only
MAX_IMAGES_PER_API_REQUEST = 3
MAX_COMPLETION_TOKENS = int(os.getenv("TADABBUR_MAX_TOKENS", "950"))  # Groq plan limit: 1000 output tokens/minute


def _api_key() -> str:
    """Streamlit Cloud Secrets take priority; local .env is the fallback."""
    try:
        secret = st.secrets.get("GROQ_API_KEY", "")
    except Exception:
        secret = ""
    return str(secret or os.getenv("GROQ_API_KEY", "")).strip()


def _rate_limit_message(exc: Exception) -> str:
    """Turn Groq's 429 response into a useful, non-sensitive explanation."""
    response = getattr(exc, "response", None)
    headers = getattr(response, "headers", {}) or {}
    body = getattr(exc, "body", None)
    if not isinstance(body, dict):
        try:
            body = response.json() if response is not None else {}
        except Exception:
            body = {}
    error = body.get("error", {}) if isinstance(body, dict) else {}
    detail = str(error.get("message", "")) if isinstance(error, dict) else ""
    detail_lower = detail.lower()

    reset = headers.get("x-ratelimit-reset-requests") if "request" in detail_lower or "day" in detail_lower else headers.get("x-ratelimit-reset-tokens")
    retry_after = headers.get("retry-after")
    wait = retry_after or reset or "a little while"

    if "tokens per minute" in detail_lower or "token" in detail_lower and "minute" in detail_lower:
        reason = "the model's per-minute token limit"
    elif "requests per day" in detail_lower or "per day" in detail_lower:
        reason = "the model's daily request limit"
    elif "requests per minute" in detail_lower or "per minute" in detail_lower:
        reason = "the model's per-minute request limit"
    elif "tokens per day" in detail_lower:
        reason = "the model's daily token limit"
    elif detail:
        reason = "a Groq usage limit"
    else:
        reason = "a Groq usage limit (the response did not identify which quota)"

    if "request too large" in detail_lower:
        return "Groq limit reached: this request is bigger than your plan allows per minute. Lower TADABBUR_MAX_TOKENS in .env, or send a smaller question or file."

    safe_detail = re.sub(r"\s+", " ", detail).strip()
    if len(safe_detail) > 260:
        safe_detail = safe_detail[:257] + "..."
    message = f"Groq limit reached: {reason}. Try again after {wait}."
    if safe_detail:
        message += f"\n\nProvider detail: {safe_detail}"
    message += "\n\nYour API key is not necessarily wrong. A 429 means Groq accepted the request but did not serve it because a usage limit was reached."
    return message


def local_response(text: str) -> str | None:
    normalized = re.sub(r"[^a-zA-Z0-9' ]", " ", text.lower()).strip()
    if normalized in {"hi", "hey", "hello", "salam", "assalamualaikum", "hii"}:
        return "Hello! I'm **Tadabbur AI**. Ask an academic question or upload a question image/PDF, and we'll understand it step by step."
    if normalized in {"thanks", "thank you", "thx", "ty"}:
        return "You're welcome! Keep exploring and asking why."
    patterns = [r"who (?:is|was) your creator", r"who (?:made|created|developed|built) you", r"who created tadabbur", r"who developed tadabbur", r"who is saad"]
    if any(re.search(pattern, normalized) for pattern in patterns):
        return "**Tadabbur AI was created and developed by Muhammad Saad Ahmed.** It is designed to make learning more conceptual, visual and interactive."
    return None


def _user_content(question: str, images: list[dict[str, Any]], pdf_text: str, filenames: list[str]):
    content: list[dict[str, Any]] = [{"type": "text", "text": f"Student question:\n{question}\n\nAttached files: {', '.join(filenames) if filenames else 'None'}" + (f"\n\nExtracted PDF text:\n{pdf_text}" if pdf_text else "")}]
    for image in images[:MAX_IMAGES_PER_API_REQUEST]:
        content.append({"type": "image_url", "image_url": {"url": image["url"]}})
    return content


def _complete(client, messages, has_images: bool):
    """Call the main model; retry once if it rejects the request or is unavailable."""
    base = {"messages": messages, "temperature": 0.25, "max_completion_tokens": MAX_COMPLETION_TOKENS}
    try:
        return client.chat.completions.create(model=MODEL, reasoning_effort="none", reasoning_format="hidden", **base)
    except Exception as exc:
        status = getattr(exc, "status_code", None)
        if status not in {400, 404}:
            raise
        if status == 400:
            return client.chat.completions.create(model=MODEL, **base)
        if has_images:
            raise
        return client.chat.completions.create(model=FALLBACK_MODEL, **base)


def ask_tutor(question: str, context: dict[str, str], images: list[dict[str, Any]], pdf_text: str, filenames: list[str], history: list[dict[str, Any]]) -> dict[str, Any]:
    key = _api_key()
    if not key:
        raise RuntimeError("GROQ_API_KEY is missing. Add it to Streamlit secrets or your local .env file.")

    messages = [{"role": "system", "content": build_system_prompt(context)}]
    for msg in history[-MAX_HISTORY_MESSAGES:]:
        if msg.get("role") in {"user", "assistant"} and isinstance(msg.get("content"), str):
            messages.append({"role": msg["role"], "content": msg["content"][:3500]})
    messages.append({"role": "user", "content": _user_content(question, images, pdf_text, filenames)})

    client = Groq(api_key=key, timeout=60, max_retries=0)
    try:
        response = _complete(client, messages, bool(images))
        answer = re.sub(r"<think>.*?</think>", "", response.choices[0].message.content or "", flags=re.S)
        return parse_response(answer)
    except Exception as exc:
        status = getattr(exc, "status_code", None)
        if status == 429:
            raise RuntimeError(_rate_limit_message(exc)) from exc
        if status in {401, 403}:
            raise RuntimeError("Groq rejected the API key. Check that GROQ_API_KEY is valid and that Streamlit Secrets does not contain an older key.") from exc
        if status and status >= 500:
            raise RuntimeError("The AI provider is temporarily unavailable. Please try again shortly.") from exc
        raise RuntimeError(f"The AI request failed: {exc}") from exc
