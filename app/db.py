import os
from decimal import Decimal

import psycopg
from psycopg.rows import dict_row

DATABASE_URL = os.environ.get(
    "DATABASE_URL", "postgresql://menuboard:menuboard@localhost:5433/menuboard"
)

CREATE_TABLE = """
CREATE TABLE IF NOT EXISTS menu_items (
    id SERIAL PRIMARY KEY,
    name TEXT NOT NULL,
    price NUMERIC(8, 2) NOT NULL
)
"""


def connect():
    return psycopg.connect(DATABASE_URL, row_factory=dict_row)


def create_table() -> None:
    with connect() as connection:
        connection.execute(CREATE_TABLE)


def is_reachable() -> bool:
    try:
        with connect() as connection:
            connection.execute("SELECT 1")
    except psycopg.Error:
        return False
    return True


def list_items() -> list[dict]:
    with connect() as connection:
        cursor = connection.execute(
            "SELECT id, name, price FROM menu_items ORDER BY id"
        )
        return cursor.fetchall()


def add_item(name: str, price: Decimal) -> dict:
    with connect() as connection:
        cursor = connection.execute(
            "INSERT INTO menu_items (name, price) VALUES (%s, %s) RETURNING id, name, price",
            (name, price),
        )
        return cursor.fetchone()


def delete_item(item_id: int) -> bool:
    with connect() as connection:
        cursor = connection.execute("DELETE FROM menu_items WHERE id = %s", (item_id,))
        return cursor.rowcount == 1
