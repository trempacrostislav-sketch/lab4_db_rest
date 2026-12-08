"""Доступ до бази даних оренди велосипедів (ЛР4) для інструмента агента.

LLM передає лише назву пункту прокату. Текст SQL зафіксований у коді,
значення передаються параметрами, доступ лише на читання (SELECT), тому
prompt injection не може змінити запит чи дані (OWASP LLM05, LLM06).
"""

import re
from typing import Any

import psycopg
from psycopg.rows import dict_row
from psycopg.types.numeric import FloatLoader

STATION_RE = re.compile(r"^[A-Za-zА-ЩЬЮЯҐЄІЇа-щьюяґєії'’ .-]{0,60}$")

AVAILABLE_SQL = """
    SELECT b.serial_number, b.brand, b.model, b.wheel_size, b.gears,
           b.price, s.name AS station, s.address
    FROM bicycles b
    JOIN stations s ON s.id = b.station_id
    WHERE b.state = 'available'
      AND (%(pattern)s = '' OR s.name ILIKE %(pattern)s)
    ORDER BY s.name, b.price, b.serial_number
    LIMIT %(limit)s
"""


def station_pattern(station: str) -> str:
    """«Політехніці» -> «%Полі%»: шукаємо за основами слів, бо LLM може
    передати назву не в називному відмінку («на Площі Ринок»)."""
    words = [w[:4] for w in station.split() if len(w) > 2]
    return "%" + "%".join(words) + "%" if words else ""


class PostgresBikeData:
    """Читання вільних велосипедів з PostgreSQL (лише SELECT)."""

    def __init__(self, dsn: str) -> None:
        self._dsn = dsn

    def available_bicycles(self, station: str, limit: int) -> list[dict[str, Any]]:
        with psycopg.connect(self._dsn, row_factory=dict_row) as conn:
            conn.adapters.register_loader("numeric", FloatLoader)
            conn.read_only = True
            rows = conn.execute(
                AVAILABLE_SQL, {"pattern": station_pattern(station), "limit": limit}
            ).fetchall()
        return [dict(row) for row in rows]
