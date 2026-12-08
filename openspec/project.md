# Project: lab4_db_rest - прокат велосипедів «ВелоЛьвів»

## Context
REST API оренди велосипедів з ЛР4 (FastAPI + PostgreSQL 18 у Docker): таблиці
stations, bicycles, customers, rentals. У ЛР8 до проєкту додається RAG-агент.

## Tech Stack
- Python 3.12+, uv, Ruff, Mypy (strict), pytest, GitHub Actions
- LangGraph, LangChain (langchain-openai), OpenRouter `openrouter/free`
- PostgreSQL через psycopg 3

## Constraints
- Ключі API лише у змінних оточення (`.env` у `.gitignore`)
- LLM ніколи не формує текст SQL; інструменти агента - лише читання
- Код залежить від вузьких інтерфейсів (ISP), щоб тестуватися без мережі й БД
