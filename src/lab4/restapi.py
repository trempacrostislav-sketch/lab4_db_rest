"""REST API оренди велосипедів (FastAPI).

Запуск: uv run uvicorn lab4.restapi:app --reload
Документація (Swagger): http://127.0.0.1:8000/docs
"""

from typing import Any

import psycopg
from fastapi import APIRouter, FastAPI, HTTPException, Query
from pydantic import BaseModel

from lab4.config import DSN
from lab4.repository import PostgresRepository, Repository
from lab4.schemas import BicycleIn, CustomerIn, RentalIn, StationIn

Row = dict[str, Any]


def crud_router(name: str, schema: type[BaseModel], repo: Repository) -> APIRouter:
    """Створює GET/POST/PUT/DELETE для ресурсу.

    Функція не знає ні про конкретну таблицю, ні про тип сховища:
    новий ресурс або нове сховище додаються без її зміни (OCP).
    """
    router = APIRouter(prefix=f"/{name}", tags=[name])

    def not_found(item_id: int) -> HTTPException:
        return HTTPException(status_code=404, detail=f"{name}/{item_id} not found")

    def dump(item: BaseModel) -> Row:
        return item.model_dump(mode="json")

    def save(action: Any, *args: Any) -> Any:
        try:
            return action(*args)
        except psycopg.errors.ForeignKeyViolation as e:
            raise HTTPException(status_code=400, detail="пов'язаний запис не існує") from e
        except psycopg.errors.UniqueViolation as e:
            raise HTTPException(status_code=409, detail="такий запис уже існує") from e

    @router.get("")
    def list_items(limit: int = Query(50, ge=1, le=200), offset: int = Query(0, ge=0)) -> list[Row]:
        return repo.list(limit, offset)

    @router.get("/{item_id}")
    def get_item(item_id: int) -> Row:
        row = repo.get(item_id)
        if row is None:
            raise not_found(item_id)
        return row

    @router.post("", status_code=201)
    def create_item(item: schema) -> Row:  # type: ignore[valid-type]
        result: Row = save(repo.create, dump(item))
        return result

    @router.put("/{item_id}")
    def update_item(item_id: int, item: schema) -> Row:  # type: ignore[valid-type]
        row: Row | None = save(repo.update, item_id, dump(item))
        if row is None:
            raise not_found(item_id)
        return row

    @router.delete("/{item_id}", status_code=204)
    def delete_item(item_id: int) -> None:
        try:
            deleted = repo.delete(item_id)
        except psycopg.errors.ForeignKeyViolation as e:
            raise HTTPException(
                status_code=409, detail="запис використовується іншими записами"
            ) from e
        if not deleted:
            raise not_found(item_id)

    return router


# Реєстр ресурсів: щоб додати новий ресурс, достатньо дописати рядок сюди.
RESOURCES: list[tuple[str, type[BaseModel]]] = [
    ("stations", StationIn),
    ("bicycles", BicycleIn),
    ("customers", CustomerIn),
    ("rentals", RentalIn),
]

app = FastAPI(title="Bicycle Rental API (варіант 21)")

for table, schema in RESOURCES:
    repository = PostgresRepository(DSN, table, list(schema.model_fields))
    app.include_router(crud_router(table, schema, repository))
