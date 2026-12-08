"""Вузькі інтерфейси агента (принцип розділення інтерфейсів, ISP).

Кожен вузол графа залежить лише від потрібного йому інтерфейсу:
  guard    -> PromptGuard        (перевірка питання на prompt injection)
  retrieve -> KnowledgeRetriever (пошук знань)
  generate -> ChatModel          (генерація відповіді)
  tools    -> BikeDataSource     (дані з бази оренди велосипедів)
Реалізації замінюються (наприклад, фейковими в тестах) без зміни графа.
"""

from collections.abc import Sequence
from dataclasses import dataclass
from typing import Any, Protocol

from langchain_core.messages import AIMessage, BaseMessage


@dataclass(frozen=True)
class Chunk:
    """Фрагмент бази знань, знайдений під час пошуку."""

    source: str
    text: str
    score: float


class PromptGuard(Protocol):
    """Безпека: повертає причину блокування або None, якщо питання безпечне."""

    def check(self, text: str) -> str | None: ...


class KnowledgeRetriever(Protocol):
    """Пошук знань: знайти фрагменти, релевантні питанню."""

    def retrieve(self, question: str, k: int = 3) -> list[Chunk]: ...


class ChatModel(Protocol):
    """Генерація: мовна модель, що вміє викликати інструменти."""

    def bind_tools(self, tools: Sequence[Any]) -> Any: ...

    def invoke(self, input: list[BaseMessage], /) -> AIMessage: ...


class BikeDataSource(Protocol):
    """Дані: вільні велосипеди (усі або на конкретному пункті прокату)."""

    def available_bicycles(self, station: str, limit: int) -> list[dict[str, Any]]: ...
