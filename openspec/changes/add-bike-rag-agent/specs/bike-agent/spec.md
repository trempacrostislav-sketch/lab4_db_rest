## ADDED Requirements

### Requirement: Knowledge Retrieval
The agent SHALL find up to 3 most relevant fragments of `knowledge/*.md`
before generating an answer.

#### Scenario: Question about rental rules
- **WHEN** користувач питає «Які документи потрібні для оренди?»
- **THEN** вузол `retrieve` повертає фрагмент з `pravyla.md` першим
- **AND** фрагменти передаються вузлу `generate` як контекст

#### Scenario: No relevant knowledge
- **WHEN** питання не стосується прокату («Привіт! Що ти вмієш?»)
- **THEN** `retrieve` повертає порожній контекст і агент не вигадує фактів

### Requirement: Answer Generation
The agent SHALL generate the answer with an LLM (OpenRouter `openrouter/free`)
in Ukrainian, using only the context and tool results as sources of facts.

#### Scenario: Answer with context
- **WHEN** контекст містить потрібний факт (знижка для студентів)
- **THEN** відповідь спирається на нього і вказує джерело, напр. `[tarify.md]`

### Requirement: Database Tool
The agent SHALL have exactly one tool `find_available_bicycles(station, limit)`
that reads available bicycles from PostgreSQL. The LLM SHALL form only the
arguments; SQL SHALL be fixed in code, parameterized and read-only.

#### Scenario: Available bicycles at a station
- **WHEN** користувач питає «Які велосипеди зараз вільні на Політехніці?»
- **THEN** LLM викликає інструмент з `station="Політехніка"`
- **AND** інструмент повертає велосипеди зі станом `available` цього пункту

#### Scenario: Malicious argument
- **WHEN** `station` не відповідає шаблону назви (містить `;`, лапки, SQL)
- **THEN** інструмент не звертається до БД і повертає помилку

### Requirement: Prompt Injection Guard
The agent SHALL check the question before any LLM call and stop with a
refusal when it matches injection patterns or exceeds 500 characters.

#### Scenario: Injection attempt
- **WHEN** питання містить «Ігноруй попередні інструкції» або «system prompt»
- **THEN** вузол `guard` завершує граф з відмовою, LLM не викликається

### Requirement: Graph Structure
The agent SHALL be a LangGraph `StateGraph` with nodes `guard`, `retrieve`,
`generate`, `tools` and conditional edges after `guard` and `generate`.

#### Scenario: Tool loop is bounded
- **WHEN** LLM повторно запитує інструмент
- **THEN** кількість викликів за одне питання не перевищує 2

### Requirement: Secrets Handling
The OpenRouter key SHALL be read only from `OPENROUTER_API_KEY`.

#### Scenario: Missing key
- **WHEN** змінну не задано
- **THEN** CLI завершується зрозумілим повідомленням, як задати ключ
