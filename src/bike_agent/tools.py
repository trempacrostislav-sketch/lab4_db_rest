"""Єдиний інструмент агента: find_available_bicycles."""

import json

from langchain_core.tools import BaseTool, tool

from bike_agent.data import STATION_RE
from bike_agent.interfaces import BikeDataSource

MAX_LIMIT = 10


def make_bike_tool(source: BikeDataSource) -> BaseTool:
    """Створює інструмент, прив'язаний до конкретного джерела даних."""

    @tool
    def find_available_bicycles(station: str = "", limit: int = 5) -> str:
        """Повертає з бази даних прокату список ВІЛЬНИХ зараз велосипедів:
        серійний номер, бренд і модель, розмір коліс, кількість передач,
        ціну оренди (грн/год) і пункт прокату. Викликай, коли питають, які
        велосипеди доступні, чи є вільний велосипед на пункті, скільки коштує
        конкретний вільний велосипед.

        Args:
            station: назва пункту прокату (напр. "Політехніка", "Площа Ринок");
                порожній рядок - шукати на всіх пунктах.
            limit: скільки велосипедів повернути (1-10).
        """
        name = station.strip()
        if not STATION_RE.fullmatch(name):
            return json.dumps({"error": "некоректна назва пункту прокату"}, ensure_ascii=False)
        limit = max(1, min(int(limit), MAX_LIMIT))
        bikes = source.available_bicycles(name, limit)
        if not bikes:
            where = f"на пункті «{name}»" if name else "на жодному пункті"
            return json.dumps({"error": f"вільних велосипедів {where} немає"}, ensure_ascii=False)
        return json.dumps(
            {"station_filter": name or "усі пункти", "count": len(bikes), "bicycles": bikes},
            ensure_ascii=False,
        )

    return find_available_bicycles
