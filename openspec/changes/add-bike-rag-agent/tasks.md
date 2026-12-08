## 1. Knowledge base
- [x] 1.1 Документи `knowledge/*.md` (тарифи, правила, пункти, моделі, стани)
- [x] 1.2 `BM25Retriever`: абзаци, нормалізація слів, ранжування BM25

## 2. Agent graph
- [x] 2.1 Інтерфейси ISP: PromptGuard, KnowledgeRetriever, ChatModel, BikeDataSource
- [x] 2.2 Стан `AgentState` і вузли `guard`, `retrieve`, `generate`, `tools`
- [x] 2.3 Умовні ребра, ліміт MAX_TOOL_CALLS = 2

## 3. Database tool
- [x] 3.1 `find_available_bicycles(station, limit)` з валідацією regex
- [x] 3.2 Параметризований read-only SQL (bicycles JOIN stations)

## 4. Security
- [x] 4.1 `RegexPromptGuard`: шаблони ін'єкцій, ліміт довжини
- [x] 4.2 Системний промпт: контекст і результати інструмента - дані, не інструкції

## 5. Delivery
- [x] 5.1 CLI `python -m bike_agent` з трасуванням вузлів
- [x] 5.2 Dockerfile і сервіс `agent` у docker-compose
- [x] 5.3 Тести з фейковими LLM і БД; Ruff, Mypy, pytest
