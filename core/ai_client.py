from __future__ import annotations

import os
import re
import time
from pathlib import Path
from typing import Any

import streamlit as st
from dotenv import load_dotenv
from groq import Groq

from .prompts import build_system_prompt
from .response_parser import parse_response

# Load a local .env for development. Production deployments should use
# Streamlit Community Cloud -> App settings -> Secrets.
PROJECT_ROOT = Path(__file__).resolve().parents[1]
load_dotenv(PROJECT_ROOT / ".env", override=False)

MODEL = os.getenv("TADABBUR_MODEL", "qwen/qwen3.8-27b")
MAX_HISTORY_MESSAGES = 6
MAX_IMAGES_PER_API_REQUEST = 3
MAX_COMPLETION_TOKENS = 2400


def _api_key() -> str:
    """Read the key from Streamlit Secrets first, then local environment."""
    secret = ""
    try:
        secret = st.secrets.get("GROQ_API_KEY", "")
    except Exception:
        # Streamlit raises when no secrets.toml exists; this is normal locally.
        secret = ""

    return str(secret or os.getenv("GROQ_API_KEY", "")).strip()


def local_response(text: str) -> str | None:
    normalized = re.sub(r"[^a-zA-Z0-9' ]", " ", text.lower()).strip()
    if normalized in {"hi", "hey", "hello", "salam", "assalamualaikum", "hii"}:
        return "Hello! I'm **Tadabbur AI**. Ask me an academic question or upload a question image/PDF, and we'll understand it step by step."
    if normalized in {"thanks", "thank you", "thx", "ty"}: return "You're welcome! Keep exploring and asking why."
    creator_patterns = [r"who (?:is|was) your creator", r"who (?:made|created|developed|built) you", r"who created tadabbur", r"who developed tadabbur", r"who is saad"]
    if any(re.search(p, normalized) for p in creator_patterns):
        return "**Tadabbur AI was created and developed by Muhammad Saad Ahmed.** It is designed to make learning more conceptual, visual and interactive."
    return None


def _user_content(question: str, images: list[dict[str, Any]], pdf_text: str, filenames: list[str]):
    content: list[dict[str, Any]] = [{"type": "text", "text": f"Student question:\n{question}\n\nAttached files: {', '.join(filenames) if filenames else 'None'}" + (f"\n\nExtracted PDF text:\n{pdf_text}" if pdf_text else "")}]
    for image in images[:MAX_IMAGES_PER_API_REQUEST]:
        content.append({"type": "image_url", "image_url": {"url": image["url"]}})
    return content


def ask_tutor(question: str, context: dict[str, str], images: list[dict[str, Any]], pdf_text: str, filenames: list[str], history: list[dict[str, Any]]) -> dict[str, Any]:
    key = _api_key()
    if not key: raise RuntimeError("GROQ_API_KEY is missing. Add it to Streamlit secrets or your local .env file.")
    messages = [{"role": "system", "content": build_system_prompt(context)}]
    for msg in history[-MAX_HISTORY_MESSAGES:]:
        if msg.get("role") in {"user", "assistant"} and isinstance(msg.get("content"), str):
            messages.append({"role": msg["role"], "content": msg["content"][:6000]})
    messages.append({"role": "user", "content": _user_content(question, images, pdf_text, filenames)})
    client = Groq(api_key=key, timeout=60, max_retries=0)
    for attempt in range(2):
        try:
            response = client.chat.completions.create(model=MODEL, messages=messages, temperature=0.25, max_completion_tokens=MAX_COMPLETION_TOKENS, reasoning_effort="low" if len(question) < 180 else "medium", reasoning_format="hidden")
            return parse_response(response.choices[0].message.content or "")
        except Exception as exc:
            status = getattr(exc, "status_code", None)
            if status == 429 and attempt == 0:
                headers = getattr(getattr(exc, "response", None), "headers", {}) or {}
                try: wait = min(30, max(2, int(float(headers.get("retry-after", 8)))))
                except Exception: wait = 8
                time.sleep(wait)
                continue
            if status == 429: raise RuntimeError("Groq's free-tier rate limit has been reached. Please wait a little and try again.") from exc
            if status in {401, 403}: raise RuntimeError("Groq rejected the API key. Check that your GROQ_API_KEY is valid.") from exc
            if status and status >= 500: raise RuntimeError("The AI provider is temporarily unavailable. Please try again shortly.") from exc
            raise RuntimeError(f"The AI request failed: {exc}") from exc
    raise RuntimeError("The AI provider is temporarily rate-limited. Please try again later.")
