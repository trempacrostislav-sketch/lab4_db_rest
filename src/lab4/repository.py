"""Шар збереження даних.

Repository - абстракція (закрита для модифікації). Новий тип сховища
(MongoDB, Redis, in-memory) додається новим класом-нащадком, без зміни
REST-шару: принцип відкритості/закритості (OCP).
"""

from abc import ABC, abstractmethod
from typing import Any

import psycopg
from psycopg import sql
from psycopg.rows import dict_row
from psycopg.types.numeric import FloatLoader

Row = dict[str, Any]


class Repository(ABC):
    @abstractmethod
    def list(self, limit: int, offset: int) -> list[Row]: ...

    @abstractmethod
    def get(self, item_id: int) -> Row | None: ...

    @abstractmethod
    def create(self, data: Row) -> Row: ...

    @abstractmethod
    def update(self, item_id: int, data: Row) -> Row | None: ...

    @abstractmethod
    def delete(self, item_id: int) -> bool: ...


class PostgresRepository(Repository):
    """Універсальний CRUD для будь-якої таблиці PostgreSQL.

    Імена таблиці й колонок підставляються через sql.Identifier, значення -
    через параметри %s, тому SQL-ін'єкція неможлива.
    """

    def __init__(self, dsn: str, table: str, columns: list[str]) -> None:
        self._dsn = dsn
        self._table = sql.Identifier(table)
        self._columns = columns

    def _connect(self) -> psycopg.Connection[Row]:
        conn = psycopg.connect(self._dsn, row_factory=dict_row)
        # numeric -> float, щоб у JSON були числа, а не рядки
        conn.adapters.register_loader("numeric", FloatLoader)
        return conn

    def list(self, limit: int, offset: int) -> list[Row]:
        query = sql.SQL("SELECT * FROM {} ORDER BY id LIMIT %s OFFSET %s").format(self._table)
        with self._connect() as conn:
            return conn.execute(query, (limit, offset)).fetchall()

    def get(self, item_id: int) -> Row | None:
        query = sql.SQL("SELECT * FROM {} WHERE id = %s").format(self._table)
        with self._connect() as conn:
            return conn.execute(query, (item_id,)).fetchone()

    def create(self, data: Row) -> Row:
        query = sql.SQL("INSERT INTO {} ({}) VALUES ({}) RETURNING *").format(
            self._table,
            sql.SQL(", ").join(map(sql.Identifier, self._columns)),
            sql.SQL(", ").join(sql.Placeholder() * len(self._columns)),
        )
        with self._connect() as conn:
            row = conn.execute(query, [data[c] for c in self._columns]).fetchone()
        assert row is not None
        return row

    def update(self, item_id: int, data: Row) -> Row | None:
        query = sql.SQL("UPDATE {} SET {} WHERE id = %s RETURNING *").format(
            self._table,
            sql.SQL(", ").join(sql.SQL("{} = %s").format(sql.Identifier(c)) for c in self._columns),
        )
        params = [data[c] for c in self._columns] + [item_id]
        with self._connect() as conn:
            return conn.execute(query, params).fetchone()

    def delete(self, item_id: int) -> bool:
        query = sql.SQL("DELETE FROM {} WHERE id = %s").format(self._table)
        with self._connect() as conn:
            return conn.execute(query, (item_id,)).rowcount > 0
