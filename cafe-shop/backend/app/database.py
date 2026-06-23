import os
import sqlite3
from contextlib import contextmanager
from pathlib import Path


DATABASE_PATH = Path(os.getenv("DATABASE_PATH", "cafe_shop.db"))


@contextmanager
def get_connection():
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    try:
        yield connection
        connection.commit()
    finally:
        connection.close()


def init_db():
    with get_connection() as db:
        db.executescript(
            """
            CREATE TABLE IF NOT EXISTS menu_items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                description TEXT NOT NULL DEFAULT '',
                price REAL NOT NULL,
                category TEXT NOT NULL,
                image_url TEXT NOT NULL DEFAULT '',
                is_available INTEGER NOT NULL DEFAULT 1
            );

            CREATE TABLE IF NOT EXISTS orders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                customer_name TEXT NOT NULL,
                customer_phone TEXT NOT NULL,
                note TEXT NOT NULL DEFAULT '',
                status TEXT NOT NULL DEFAULT 'pending_payment',
                payment_status TEXT NOT NULL DEFAULT 'waiting',
                payment_method TEXT NOT NULL DEFAULT 'khqr',
                total REAL NOT NULL,
                qr_payload TEXT NOT NULL DEFAULT '',
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS order_items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                order_id INTEGER NOT NULL,
                menu_item_id INTEGER NOT NULL,
                quantity INTEGER NOT NULL,
                unit_price REAL NOT NULL,
                FOREIGN KEY(order_id) REFERENCES orders(id),
                FOREIGN KEY(menu_item_id) REFERENCES menu_items(id)
            );
            """
        )


def seed_menu():
    with get_connection() as db:
        count = db.execute("SELECT COUNT(*) AS total FROM menu_items").fetchone()["total"]
        if count:
            return

        db.executemany(
            """
            INSERT INTO menu_items (name, description, price, category, image_url)
            VALUES (?, ?, ?, ?, ?)
            """,
            [
                (
                    "Iced Latte",
                    "Espresso, cold milk, and a gentle foam finish.",
                    2.75,
                    "Coffee",
                    "https://images.unsplash.com/photo-1517701604599-bb29b565090c?auto=format&fit=crop&w=900&q=80",
                ),
                (
                    "Khmer Milk Coffee",
                    "Bold coffee with sweet condensed milk over ice.",
                    2.25,
                    "Coffee",
                    "https://images.unsplash.com/photo-1509042239860-f550ce710b93?auto=format&fit=crop&w=900&q=80",
                ),
                (
                    "Matcha Latte",
                    "Ceremonial matcha with chilled milk.",
                    3.25,
                    "Tea",
                    "https://images.unsplash.com/photo-1515823064-d6e0c04616a7?auto=format&fit=crop&w=900&q=80",
                ),
                (
                    "Passion Soda",
                    "Passion fruit, lime, mint, and sparkling water.",
                    2.5,
                    "Refreshers",
                    "https://images.unsplash.com/photo-1544145945-f90425340c7e?auto=format&fit=crop&w=900&q=80",
                ),
                (
                    "Butter Croissant",
                    "Flaky pastry baked fresh each morning.",
                    1.95,
                    "Bakery",
                    "https://images.unsplash.com/photo-1555507036-ab1f4038808a?auto=format&fit=crop&w=900&q=80",
                ),
                (
                    "Chicken Baguette",
                    "Grilled chicken, herbs, pickles, and house sauce.",
                    4.5,
                    "Food",
                    "https://images.unsplash.com/photo-1553909489-cd47e0907980?auto=format&fit=crop&w=900&q=80",
                ),
            ],
        )
