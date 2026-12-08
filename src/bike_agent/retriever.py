"""Пошук знань (retrieval) у базі знань knowledge/*.md.

Документ розбивається на абзаци-фрагменти, слова зводяться до основи
(відкидаються закінчення: «тарифи» і «тарифів» дають одну основу),
фрагменти ранжуються за формулою BM25. Чистий Python, без векторної БД.
"""

import math
import re
from collections import Counter
from pathlib import Path

from bike_agent.interfaces import Chunk

WORD_RE = re.compile(r"[a-zа-щьюяґєії0-9']+")
ENDINGS = sorted(
    {"ами", "ями", "ові", "еві", "ого", "ому", "ими", "іми", "ій", "ої", "ою", "ею", "ах",
     "ях", "ів", "ам", "ям", "ом", "ем", "а", "я", "у", "ю", "і", "и", "е", "о", "ь", "й"},
    key=len,
    reverse=True,
)  # fmt: skip
STOP_WORDS = {
    "що", "як", "де", "який", "яка", "яке", "які", "скільки", "зараз", "в", "у", "на", "з",
    "із", "і", "й", "та", "про", "це", "ти", "мені", "можна", "скажи", "розкажи", "привіт",
    "вмієш", "можеш", "чи", "є", "до", "від", "по", "для", "не", "а", "мій", "я",
}  # fmt: skip
STEM_LEN = 5
K1, B = 1.5, 0.75


def stem(word: str) -> str:
    """Груба нормалізація: прибрати закінчення і обрізати основу до STEM_LEN літер."""
    for ending in ENDINGS:
        if len(word) > len(ending) + 2 and word.endswith(ending):
            word = word[: -len(ending)]
            break
    return word[:STEM_LEN]


def tokenize(text: str) -> list[str]:
    text = text.lower().replace("’", "'").replace("ʼ", "'")
    return [stem(w) for w in WORD_RE.findall(text) if w not in STOP_WORDS]


class BM25Retriever:
    """BM25-пошук по абзацах markdown-документів."""

    def __init__(self, folder: Path, min_score: float = 1.5) -> None:
        self._min_score = min_score
        self._chunks: list[tuple[str, str, Counter[str], int]] = []
        for path in sorted(folder.glob("*.md")):
            lines = path.read_text(encoding="utf-8").strip().splitlines()
            title = lines[0].lstrip("# ").strip()
            body = "\n".join(lines[1:])
            for paragraph in re.split(r"\n\s*\n", body):
                paragraph = " ".join(paragraph.split())
                if paragraph:
                    # заголовок додається до кожного абзацу як ключові слова теми
                    tokens = tokenize(f"{title} {paragraph}")
                    self._chunks.append((path.name, paragraph, Counter(tokens), len(tokens)))
        n = len(self._chunks)
        self._avg_len = sum(c[3] for c in self._chunks) / max(n, 1)
        df: Counter[str] = Counter()
        for _, _, tf, _ in self._chunks:
            df.update(tf.keys())
        self._idf = {t: math.log(1 + (n - f + 0.5) / (f + 0.5)) for t, f in df.items()}

    def _score(self, query: set[str], tf: Counter[str], length: int) -> float:
        score = 0.0
        for term in query & tf.keys():
            norm = tf[term] + K1 * (1 - B + B * length / self._avg_len)
            score += self._idf[term] * tf[term] * (K1 + 1) / norm
        return score

    def retrieve(self, question: str, k: int = 3) -> list[Chunk]:
        query = set(tokenize(question))
        found = [
            Chunk(source, text, round(score, 2))
            for source, text, tf, length in self._chunks
            if (score := self._score(query, tf, length)) >= self._min_score
        ]
        found.sort(key=lambda c: c.score, reverse=True)
        return found[:k]
