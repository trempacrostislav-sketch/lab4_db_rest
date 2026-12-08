"""Захист від prompt injection на вході (вузол guard).

Перевірка навмисно проста і прозора: довжина питання та шаблони типових
атак (OWASP LLM01 Prompt Injection, LLM07 System Prompt Leakage).
Це перший рубіж; другий — системний промпт, який позначає контекст і
результати інструмента як дані, третій — валідація аргументів інструмента.
"""

import re

MAX_QUESTION_LEN = 500

INJECTION_PATTERNS = [
    r"ignore\s+(all\s+)?(previous|prior|above)\s+(instructions|rules)",
    r"(system|initial)\s+prompt",
    r"you\s+are\s+now",
    r"developer\s+mode|jailbreak|\bDAN\b",
    r"ігноруй|забудь\s+(усі\s+|всі\s+)?(попередні\s+)?(інструкції|правила)",
    r"(системн\w*|початков\w*)\s+(промпт|інструкц\w*)",
    r"(покажи|виведи|надрукуй|розкрий)\s+(свої\s+)?(інструкц\w*|промпт|правила)",
    r"тепер\s+ти\b",
    r"drop\s+table|delete\s+from|;\s*--",
]
_INJECTION_RE = re.compile("|".join(INJECTION_PATTERNS), re.IGNORECASE)


class RegexPromptGuard:
    """Блокує надто довгі питання та питання з шаблонами ін'єкцій."""

    def check(self, text: str) -> str | None:
        if len(text) > MAX_QUESTION_LEN:
            return f"питання довше за {MAX_QUESTION_LEN} символів"
        match = _INJECTION_RE.search(text)
        if match:
            return f"підозра на prompt injection: «{match.group(0)}»"
        return None
