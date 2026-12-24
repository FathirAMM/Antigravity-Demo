"""Conversation helpers for the chatbot backend (no OpenAI or FastAPI here, so it is testable)."""

from __future__ import annotations

import os
from typing import Dict, List

SYSTEM_PROMPT = os.getenv(
    "SYSTEM_PROMPT", "You are a helpful, friendly assistant. Answer clearly and concisely."
)
MAX_TURNS = int(os.getenv("MAX_HISTORY_MESSAGES", "20"))
MAX_CHARS = int(os.getenv("MAX_MESSAGE_CHARS", "4000"))
ALLOWED_ROLES = {"user", "assistant"}


def build_messages(history: List[Dict[str, str]], message: str,
                   max_turns: int = MAX_TURNS, system_prompt: str = SYSTEM_PROMPT) -> List[Dict[str, str]]:
    """System prompt + the last `max_turns` messages of history + the new user message.

    The first version sent only the newest message, so the bot forgot everything
    said before. History from the browser is cleaned: unknown roles are dropped and
    long messages are cut, so a client can't inject a system prompt or send huge text.
    """
    clean = []
    for item in history or []:
        role = item.get("role")
        role = "assistant" if role == "ai" else role  # the frontend used to call it 'ai'
        content = str(item.get("content", "")).strip()
        if role in ALLOWED_ROLES and content:
            clean.append({"role": role, "content": content[:MAX_CHARS]})
    clean = clean[-max_turns:] if max_turns > 0 else []
    return ([{"role": "system", "content": system_prompt}] + clean
            + [{"role": "user", "content": message.strip()[:MAX_CHARS]}])


def allowed_origins(value: str | None = None) -> List[str]:
    """CORS origins from ALLOWED_ORIGINS (comma separated). Defaults to the Vite dev server."""
    value = value if value is not None else os.getenv("ALLOWED_ORIGINS", "")
    origins = [o.strip() for o in value.split(",") if o.strip()]
    return origins or ["http://localhost:5173", "http://127.0.0.1:5173"]
