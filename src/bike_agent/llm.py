"""Мовна модель через OpenRouter (OpenAI-сумісний API)."""

import os

from langchain_openai import ChatOpenAI

OPENROUTER_URL = "https://openrouter.ai/api/v1"


class MissingApiKeyError(RuntimeError):
    pass


def make_llm() -> ChatOpenAI:
    # ключ лише зі змінної оточення; файл .env внесено до .gitignore
    api_key = os.getenv("OPENROUTER_API_KEY", "").strip()
    if not api_key:
        raise MissingApiKeyError(
            "Не задано OPENROUTER_API_KEY. Додайте у файл .env рядок\n"
            "OPENROUTER_API_KEY=sk-or-v1-...  (ключ: https://openrouter.ai/settings/keys)"
        )
    return ChatOpenAI(
        model=os.getenv("OPENROUTER_MODEL", "openrouter/free"),
        base_url=OPENROUTER_URL,
        api_key=api_key,  # type: ignore[arg-type]
        temperature=0.2,
        timeout=90,
        max_retries=2,
    )
