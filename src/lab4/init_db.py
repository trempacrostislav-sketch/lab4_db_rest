"""Ініціалізація БД: створення таблиць і початкові дані (70 записів).

Запуск:            uv run python -m lab4.init_db
Перестворити все:  uv run python -m lab4.init_db --reset
"""

import random
import sys
from datetime import datetime, timedelta
from typing import Any

import psycopg

from lab4.config import DSN

Conn = psycopg.Connection[tuple[Any, ...]]

DROP = "DROP TABLE IF EXISTS rentals, bicycles, customers, stations CASCADE"

DDL = (
    """
    CREATE TABLE IF NOT EXISTS stations (
        id serial PRIMARY KEY,
        name text NOT NULL,
        address text NOT NULL
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS bicycles (
        id serial PRIMARY KEY,
        serial_number text NOT NULL UNIQUE,
        brand text NOT NULL,
        model text NOT NULL,
        wheel_size numeric(4, 1) NOT NULL,
        gears integer NOT NULL CHECK (gears BETWEEN 1 AND 30),
        price numeric(8, 2) NOT NULL CHECK (price > 0),
        mileage_km numeric(10, 1) NOT NULL DEFAULT 0 CHECK (mileage_km >= 0),
        state text NOT NULL DEFAULT 'available'
            CHECK (state IN ('available', 'rented', 'service')),
        station_id integer REFERENCES stations (id)
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS customers (
        id serial PRIMARY KEY,
        full_name text NOT NULL,
        email text NOT NULL UNIQUE,
        phone text NOT NULL
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS rentals (
        id serial PRIMARY KEY,
        customer_id integer NOT NULL REFERENCES customers (id),
        bicycle_id integer NOT NULL REFERENCES bicycles (id),
        started_at timestamptz NOT NULL,
        distance_km numeric(8, 1) NOT NULL DEFAULT 0 CHECK (distance_km >= 0)
    )
    """,
)

STATIONS = [
    ("Центральний вокзал", "вул. Городоцька, 1, Львів"),
    ("Площа Ринок", "пл. Ринок, 10, Львів"),
    ("Парк Стрийський", "вул. Стрийська, 100, Львів"),
    ("Політехніка", "вул. Степана Бандери, 12, Львів"),
    ("Високий Замок", "вул. Високий Замок, 1, Львів"),
]

MODELS = [
    ("Trek", "Marlin 5"),
    ("Giant", "Talon 3"),
    ("Cube", "Aim Pro"),
    ("Merida", "Big Nine"),
    ("Scott", "Aspect 950"),
]

CUSTOMERS = [
    "Taras Koval",
    "Olena Shevchenko",
    "Andrii Bondar",
    "Iryna Melnyk",
    "Maksym Tkachenko",
    "Sofiia Kravets",
    "Dmytro Boyko",
    "Natalia Lysenko",
    "Yurii Savchenko",
    "Kateryna Moroz",
    "Bohdan Polishchuk",
    "Oksana Kovalenko",
    "Vasyl Petrenko",
    "Halyna Rudenko",
    "Ihor Marchenko",
]


def insert(conn: Conn, query: str, params: tuple[Any, ...]) -> int:
    row = conn.execute(query, params).fetchone()
    assert row is not None
    return int(row[0])


def seed(conn: Conn) -> None:
    rng = random.Random(42)

    station_ids = [
        insert(
            conn,
            "INSERT INTO stations (name, address) VALUES (%s, %s) RETURNING id",
            (name, address),
        )
        for name, address in STATIONS
    ]

    bicycle_ids: list[int] = []
    for i in range(20):
        brand, model = MODELS[i % len(MODELS)]
        bicycle_ids.append(
            insert(
                conn,
                "INSERT INTO bicycles (serial_number, brand, model, wheel_size, gears, price,"
                " mileage_km, state, station_id) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)"
                " RETURNING id",
                (
                    f"{brand[:2].upper()}-{100000 + i}",
                    brand,
                    model,
                    rng.choice([26, 27.5, 28, 29]),
                    rng.choice([1, 7, 18, 21, 24, 27]),
                    rng.choice([80, 100, 120, 150]),
                    round(rng.uniform(0, 3000), 1),
                    rng.choice(["available", "available", "rented", "service"]),
                    station_ids[i % len(station_ids)],
                ),
            )
        )

    customer_ids: list[int] = []
    for i, full_name in enumerate(CUSTOMERS):
        first, last = full_name.lower().split()
        customer_ids.append(
            insert(
                conn,
                "INSERT INTO customers (full_name, email, phone) VALUES (%s, %s, %s) RETURNING id",
                (full_name, f"{first}.{last}@gmail.com", f"+38067{1000000 + i * 1111:07d}"),
            )
        )

    start = datetime(2026, 6, 1, 8, 0)
    for _ in range(30):
        conn.execute(
            "INSERT INTO rentals (customer_id, bicycle_id, started_at, distance_km)"
            " VALUES (%s, %s, %s, %s)",
            (
                rng.choice(customer_ids),
                rng.choice(bicycle_ids),
                start + timedelta(hours=rng.randint(0, 24 * 150)),
                round(rng.uniform(1, 40), 1),
            ),
        )


def main() -> None:
    with psycopg.connect(DSN) as conn:
        if "--reset" in sys.argv:
            conn.execute(DROP)
        for statement in DDL:
            conn.execute(statement)
        row = conn.execute("SELECT count(*) FROM stations").fetchone()
        assert row is not None
        if row[0] == 0:
            seed(conn)
            print("Таблиці створено, дані додано (70 записів).")
        else:
            print("Дані вже є, пропускаю заповнення (--reset щоб перестворити).")


if __name__ == "__main__":
    main()
