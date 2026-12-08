# Change: Add RAG agent for bicycle rental questions

## Why
Клієнти прокату ставлять однакові питання («скільки коштує оренда на день?»,
«які документи потрібні?», «чи є вільний велосипед на Політехніці?»). Агент має
відповідати природною мовою, спираючись на правила сервісу та актуальні дані БД,
а не на «пам'ять» мовної моделі.

## What Changes
- Пакет `bike_agent` - RAG-система на один крок у вигляді графа LangGraph:
  `guard` → `retrieve` → `generate` → (за потреби) `tools` → `generate`.
- База знань `knowledge/*.md`: тарифи, правила, пункти прокату, моделі, стани.
- Інструмент `find_available_bicycles` - вільні велосипеди з PostgreSQL ЛР4.
- Вузол `guard` - захист від prompt injection на вході.
- CLI `python -m bike_agent "питання"` з трасуванням вузлів; сервіс Docker `agent`.

## Impact
- Affected specs: `bike-agent` (нова можливість)
- Affected code: `src/bike_agent/`, `knowledge/`, `tests/test_agent.py`,
  `Dockerfile`, `docker-compose.yaml`, `pyproject.toml`
- REST API ЛР4 не змінюється
