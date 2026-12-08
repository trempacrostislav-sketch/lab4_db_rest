"""CLI RAG-агента «ВелоЛьвів».

Запуск:  docker compose run --rm agent "Скільки коштує оренда на день?"
Без питання - інтерактивний режим (вихід: порожній рядок).
"""

import json
import sys
from pathlib import Path
from typing import Any

from langchain_core.messages import AIMessage, ToolMessage

from bike_agent.data import PostgresBikeData
from bike_agent.graph import build_graph
from bike_agent.guard import RegexPromptGuard
from bike_agent.llm import MissingApiKeyError, make_llm
from bike_agent.retriever import BM25Retriever
from bike_agent.tools import make_bike_tool
from lab4.config import DSN

KNOWLEDGE_DIR = Path(__file__).resolve().parents[2] / "knowledge"
LINE = "-" * 72


def short(text: str, limit: int = 100) -> str:
    text = " ".join(text.split())
    return text if len(text) <= limit else text[: limit - 1] + "…"


def print_update(node: str, update: dict[str, Any]) -> None:
    if node == "guard":
        reason = update["blocked"]
        print(f"[guard] {'ЗАБЛОКОВАНО: ' + reason if reason else 'питання безпечне'}")
    elif node == "retrieve":
        chunks = update["context"]
        print(f"[retrieve] знайдено фрагментів у базі знань: {len(chunks)}")
        for c in chunks:
            print(f"    • {c.source} (score {c.score}): {short(c.text, 80)}")
    elif node == "generate":
        message = update["messages"][-1]
        assert isinstance(message, AIMessage)
        model = message.response_metadata.get("model_name", "?")
        for call in message.tool_calls:
            args = json.dumps(call["args"], ensure_ascii=False)
            print(f"[generate] LLM ({model}) викликає інструмент {call['name']}({args})")
        if not message.tool_calls:
            print(f"[generate] LLM ({model}) сформувала відповідь")
    elif node == "tools":
        for message in update["messages"]:
            assert isinstance(message, ToolMessage)
            print(f"[tools] результат з БД: {short(str(message.content), 300)}")


def ask(app: Any, question: str) -> None:
    print(LINE)
    print(f"Питання: {question}")
    print(LINE)
    answer = ""
    for step in app.stream({"question": question}, stream_mode="updates"):
        for node, update in step.items():
            print_update(node, update)
            if update.get("messages") and isinstance(update["messages"][-1], AIMessage):
                answer = str(update["messages"][-1].content)
    print(LINE)
    print(f"Відповідь агента:\n{answer.strip() or '(модель не повернула текст)'}")
    print(LINE)


def main() -> None:
    try:
        llm = make_llm()
    except MissingApiKeyError as error:
        sys.exit(str(error))
    app = build_graph(
        RegexPromptGuard(),
        BM25Retriever(KNOWLEDGE_DIR),
        llm,
        [make_bike_tool(PostgresBikeData(DSN))],
    )
    if len(sys.argv) > 1:
        ask(app, " ".join(sys.argv[1:]))
        return
    print("Агент «ВелоЛьвів». Введіть питання (порожній рядок - вихід).")
    while question := input("> ").strip():
        ask(app, question)


if __name__ == "__main__":
    main()
