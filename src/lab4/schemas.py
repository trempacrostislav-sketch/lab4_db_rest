"""Схеми вхідних даних REST API з валідацією регулярними виразами."""

from datetime import datetime

from pydantic import BaseModel, Field, field_validator

from lab4.domain import (
    ALLOWED_WHEELS,
    EMAIL_RE,
    MAX_GEARS,
    PHONE_RE,
    SERIAL_RE,
    BicycleState,
)


class StationIn(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    address: str = Field(min_length=1, max_length=200)


class BicycleIn(BaseModel):
    serial_number: str = Field(examples=["TR-100099"])
    brand: str = Field(min_length=1, max_length=50)
    model: str = Field(min_length=1, max_length=50)
    wheel_size: float = Field(examples=[29])
    gears: int = Field(ge=1, le=MAX_GEARS)
    price: float = Field(gt=0)
    mileage_km: float = Field(default=0, ge=0)
    state: BicycleState = BicycleState.AVAILABLE
    station_id: int | None = None

    @field_validator("serial_number")
    @classmethod
    def check_serial(cls, v: str) -> str:
        if not SERIAL_RE.fullmatch(v):
            raise ValueError("формат серійного номера: XX-000000 (напр. TR-100099)")
        return v

    @field_validator("wheel_size")
    @classmethod
    def check_wheel(cls, v: float) -> float:
        if v not in ALLOWED_WHEELS:
            raise ValueError(f"допустимі розміри коліс: {sorted(ALLOWED_WHEELS)}")
        return v


class CustomerIn(BaseModel):
    full_name: str = Field(min_length=1, max_length=100)
    email: str = Field(examples=["taras.koval@gmail.com"])
    phone: str = Field(examples=["+380671234567"])

    @field_validator("email")
    @classmethod
    def check_email(cls, v: str) -> str:
        if not EMAIL_RE.fullmatch(v):
            raise ValueError("невірний формат email")
        return v

    @field_validator("phone")
    @classmethod
    def check_phone(cls, v: str) -> str:
        if not PHONE_RE.fullmatch(v):
            raise ValueError("телефон у форматі +380XXXXXXXXX")
        return v


class RentalIn(BaseModel):
    customer_id: int = Field(gt=0)
    bicycle_id: int = Field(gt=0)
    started_at: datetime
    distance_km: float = Field(default=0, ge=0)
