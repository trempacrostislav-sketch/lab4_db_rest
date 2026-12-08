"""Доменні класи системи оренди велосипедів (варіант 21)."""

from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import datetime
from enum import StrEnum

# Регулярні вирази для валідації (використовуються і в REST API).
# re.ASCII: \d і \w збігаються лише з ASCII, а не з усіма Unicode-цифрами.
EMAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(\.[\w-]+)+", re.ASCII)
PHONE_RE = re.compile(r"\+380\d{9}", re.ASCII)
SERIAL_RE = re.compile(r"[A-Z]{2}-\d{6}", re.ASCII)

ALLOWED_WHEELS = frozenset({12, 16, 20, 24, 26, 27.5, 28, 29})
MAX_GEARS = 30


class InvariantError(ValueError):
    """Порушено інваріант доменного об'єкта."""


class BicycleState(StrEnum):
    AVAILABLE = "available"
    RENTED = "rented"
    SERVICE = "service"


@dataclass
class Station:
    """Пункт прокату. Station 1:N Bicycle."""

    name: str
    address: str
    id: int | None = None

    def __post_init__(self) -> None:
        if not self.name.strip() or not self.address.strip():
            raise InvariantError("name і address не можуть бути порожніми")


@dataclass
class Bicycle:
    """Велосипед. Bicycle N:1 Station."""

    serial_number: str
    brand: str
    model: str
    wheel_size: float
    gears: int
    price: float
    station_id: int | None = None
    mileage_km: float = 0.0
    state: BicycleState = BicycleState.AVAILABLE
    id: int | None = None

    def __post_init__(self) -> None:
        if not SERIAL_RE.fullmatch(self.serial_number):
            raise InvariantError(f"Невірний серійний номер: {self.serial_number}")
        if not self.brand.strip() or not self.model.strip():
            raise InvariantError("brand і model не можуть бути порожніми")
        if self.wheel_size not in ALLOWED_WHEELS:
            raise InvariantError(f"Недопустимий розмір коліс: {self.wheel_size}")
        if not 1 <= self.gears <= MAX_GEARS:
            raise InvariantError(f"Кількість передач має бути 1..{MAX_GEARS}")
        if self.price <= 0:
            raise InvariantError("Ціна оренди має бути > 0")
        if self.mileage_km < 0:
            raise InvariantError("Пробіг не може бути від'ємним")


@dataclass
class Customer:
    """Клієнт. Customer N:M Bicycle (через Rental)."""

    full_name: str
    email: str
    phone: str
    id: int | None = None

    def __post_init__(self) -> None:
        if not self.full_name.strip():
            raise InvariantError("full_name не може бути порожнім")
        if not EMAIL_RE.fullmatch(self.email):
            raise InvariantError(f"Невірний email: {self.email}")
        if not PHONE_RE.fullmatch(self.phone):
            raise InvariantError(f"Невірний телефон: {self.phone}")


@dataclass
class Rental:
    """Оренда: асоціативна сутність між Customer і Bicycle."""

    customer_id: int
    bicycle_id: int
    started_at: datetime
    distance_km: float = 0.0
    id: int | None = None

    def __post_init__(self) -> None:
        if self.distance_km < 0:
            raise InvariantError("Відстань поїздки не може бути від'ємною")
