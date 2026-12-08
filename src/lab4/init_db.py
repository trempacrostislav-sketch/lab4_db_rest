"""Ініціалізація БД: створення таблиць і вставка тестових даних (75 записів)."""

from __future__ import annotations

import random
from datetime import datetime, timedelta

import psycopg
from psycopg import sql

from lab4.domain import Bicycle, Customer, Rental, Station

DSN = "postgresql://postgres:postgres@localhost:5432/postgres"

SCHEMA = """
DROP TABLE IF EXISTS rentals, bicycles, customers, stations CASCADE;

CREATE TABLE stations (
    id      serial PRIMARY KEY,
    name    varchar(100) NOT NULL UNIQUE,
    address varchar(200) NOT NULL
);

CREATE TABLE bicycles (
    id            serial PRIMARY KEY,
    serial_number varchar(9) NOT NULL UNIQUE,
    brand         varchar(50) NOT NULL,
    model         varchar(50) NOT NULL,
    wheel_size    numeric(3, 1) NOT NULL,
    gears         int NOT NULL CHECK (gears BETWEEN 1 AND 30),
    price         numeric(8, 2) NOT NULL CHECK (price > 0),
    mileage_km    numeric(10, 1) NOT NULL DEFAULT 0 CHECK (mileage_km >= 0),
    state         varchar(10) NOT NULL DEFAULT 'available'
                  CHECK (state IN ('available', 'rented', 'service')),
    station_id    int REFERENCES stations (id) ON DELETE SET NULL
);

CREATE TABLE customers (
    id        serial PRIMARY KEY,
    full_name varchar(100) NOT NULL,
    email     varchar(100) NOT NULL UNIQUE,
    phone     varchar(13) NOT NULL
);

CREATE TABLE rentals (
    id          serial PRIMARY KEY,
    customer_id int NOT NULL REFERENCES customers (id) ON DELETE CASCADE,
    bicycle_id  int NOT NULL REFERENCES bicycles (id) ON DELETE CASCADE,
    started_at  timestamptz NOT NULL,
    distance_km numeric(6, 1) NOT NULL DEFAULT 0 CHECK (distance_km >= 0)
);
"""

STATIONS = [
    ("Площа Ринок", "пл. Ринок, 1"),
    ("Політехніка", "вул. Степана Бандери, 12"),
    ("Стрийський парк", "вул. Стрийська, 2"),
    ("Вокзал", "пл. Двірцева, 1"),
    ("Сихів", "просп. Червоної Калини, 60"),
]

MODELS = [
    ("Trek", "Marlin 5"),
    ("Giant", "Talon 3"),
    ("Cube", "Aim Pro"),
    ("Merida", "Big.Nine 20"),
    ("Author", "Solution"),
    ("Specialized", "Rockhopper"),
]
WHEELS: list[float] = [20, 24, 26, 27.5, 28, 29]
GEARS = [1, 7, 18, 21, 24]

FIRST_NAMES = [
    ("Андрій", "andrii"),
    ("Олена", "olena"),
    ("Тарас", "taras"),
    ("Ірина", "iryna"),
    ("Максим", "maksym"),
]
LAST_NAMES = [("Коваль", "koval"), ("Мельник", "melnyk"), ("Бойко", "boiko")]

BICYCLES_COUNT = 25
RENTALS_COUNT = 30


def make_bicycles(station_ids: list[int]) -> list[Bicycle]:
    bikes = []
    for i in range(BICYCLES_COUNT):
        brand, model = random.choice(MODELS)
        bikes.append(
            Bicycle(
                serial_number=f"{brand[:2].upper()}-{100000 + i:06d}",
                brand=brand,
                model=model,
                wheel_size=random.choice(WHEELS),
                gears=random.choice(GEARS),
                price=round(random.uniform(80, 300), 2),
                station_id=random.choice(station_ids),
            )
        )
    return bikes


def make_customers() -> list[Customer]:
    customers = []
    for i, ((first, first_lat), (last, last_lat)) in enumerate(
        (f, ln) for f in FIRST_NAMES for ln in LAST_NAMES
    ):
        customers.append(
            Customer(
                full_name=f"{first} {last}",
                email=f"{first_lat}.{last_lat}{i}@gmail.com",
                phone=f"+38067{random.randint(0, 9_999_999):07d}",
            )
        )
    return customers


def make_rentals(customer_ids: list[int], bicycle_ids: list[int]) -> list[Rental]:
    now = datetime.now().astimezone()
    return [
        Rental(
            customer_id=random.choice(customer_ids),
            bicycle_id=random.choice(bicycle_ids),
            started_at=now - timedelta(days=random.randint(0, 60), hours=random.randint(0, 23)),
            distance_km=round(random.uniform(1, 40), 1),
        )
        for _ in range(RENTALS_COUNT)
    ]


def main() -> None:
    random.seed(21)  # варіант 21: дані відтворювані між запусками
    with psycopg.connect(DSN) as conn:
        conn.execute(SCHEMA)

        station_ids = []
        for name, address in STATIONS:
            s = Station(name, address)
            row = conn.execute(
                "INSERT INTO stations (name, address) VALUES (%s, %s) RETURNING id",
                (s.name, s.address),
            ).fetchone()
            assert row is not None
            station_ids.append(row[0])

        bicycle_ids = []
        for b in make_bicycles(station_ids):
            row = conn.execute(
                "INSERT INTO bicycles (serial_number, brand, model, wheel_size, "
                "gears, price, station_id) VALUES (%s, %s, %s, %s, %s, %s, %s) "
                "RETURNING id",
                (
                    b.serial_number,
                    b.brand,
                    b.model,
                    b.wheel_size,
                    b.gears,
                    b.price,
                    b.station_id,
                ),
            ).fetchone()
            assert row is not None
            bicycle_ids.append(row[0])

        customer_ids = []
        for c in make_customers():
            row = conn.execute(
                "INSERT INTO customers (full_name, email, phone) VALUES (%s, %s, %s) RETURNING id",
                (c.full_name, c.email, c.phone),
            ).fetchone()
            assert row is not None
            customer_ids.append(row[0])

        with conn.cursor() as cur:
            cur.executemany(
                "INSERT INTO rentals (customer_id, bicycle_id, started_at, "
                "distance_km) VALUES (%s, %s, %s, %s)",
                [
                    (r.customer_id, r.bicycle_id, r.started_at, r.distance_km)
                    for r in make_rentals(customer_ids, bicycle_ids)
                ],
            )

        # пробіг велосипеда = сума відстаней його оренд
        conn.execute(
            "UPDATE bicycles b SET mileage_km = COALESCE("
            "(SELECT SUM(distance_km) FROM rentals r WHERE r.bicycle_id = b.id), 0)"
        )

        for table in ("stations", "bicycles", "customers", "rentals"):
            count = conn.execute(
                sql.SQL("SELECT COUNT(*) FROM {}").format(sql.Identifier(table))
            ).fetchone()
            print(f"{table:<10} {count[0] if count else 0}")


if __name__ == "__main__":
    main()
