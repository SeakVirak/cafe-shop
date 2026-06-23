from typing import Literal

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from .database import get_connection, init_db, seed_menu
from .khqr import create_khqr_payload
from .telegram_bot import send_order_notification


load_dotenv()

app = FastAPI(title="Cafe Shop API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://127.0.0.1:5173", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class OrderItemIn(BaseModel):
    menu_item_id: int
    quantity: int = Field(ge=1, le=20)


class OrderCreate(BaseModel):
    customer_name: str = Field(min_length=1, max_length=80)
    customer_phone: str = Field(min_length=5, max_length=30)
    note: str = Field(default="", max_length=300)
    items: list[OrderItemIn] = Field(min_length=1)


class OrderStatusUpdate(BaseModel):
    status: Literal["pending_payment", "paid", "preparing", "ready", "completed", "cancelled"]
    payment_status: Literal["waiting", "paid", "failed", "refunded"] | None = None


@app.on_event("startup")
def startup():
    init_db()
    seed_menu()


def row_to_dict(row):
    return dict(row) if row else None


@app.get("/health")
def health():
    return {"ok": True}


@app.get("/menu")
def list_menu():
    with get_connection() as db:
        rows = db.execute(
            "SELECT * FROM menu_items WHERE is_available = 1 ORDER BY category, name"
        ).fetchall()
    return [row_to_dict(row) for row in rows]


@app.post("/orders", status_code=201)
def create_order(payload: OrderCreate):
    requested = {item.menu_item_id: item.quantity for item in payload.items}
    placeholders = ",".join("?" for _ in requested)

    with get_connection() as db:
        menu_rows = db.execute(
            f"SELECT * FROM menu_items WHERE id IN ({placeholders}) AND is_available = 1",
            tuple(requested.keys()),
        ).fetchall()

        if len(menu_rows) != len(requested):
            raise HTTPException(status_code=400, detail="One or more menu items are unavailable.")

        order_items = []
        total = 0.0
        for row in menu_rows:
            quantity = requested[row["id"]]
            line_total = row["price"] * quantity
            total += line_total
            order_items.append(
                {
                    "menu_item_id": row["id"],
                    "name": row["name"],
                    "quantity": quantity,
                    "unit_price": row["price"],
                }
            )

        cursor = db.execute(
            """
            INSERT INTO orders (customer_name, customer_phone, note, total)
            VALUES (?, ?, ?, ?)
            """,
            (payload.customer_name, payload.customer_phone, payload.note, round(total, 2)),
        )
        order_id = cursor.lastrowid
        qr_payload = create_khqr_payload(order_id, total)

        db.execute("UPDATE orders SET qr_payload = ? WHERE id = ?", (qr_payload, order_id))
        db.executemany(
            """
            INSERT INTO order_items (order_id, menu_item_id, quantity, unit_price)
            VALUES (?, ?, ?, ?)
            """,
            [
                (order_id, item["menu_item_id"], item["quantity"], item["unit_price"])
                for item in order_items
            ],
        )

        order = row_to_dict(db.execute("SELECT * FROM orders WHERE id = ?", (order_id,)).fetchone())

    send_order_notification(order, order_items)
    return {"order": order, "items": order_items}


@app.get("/orders")
def list_orders():
    with get_connection() as db:
        orders = db.execute("SELECT * FROM orders ORDER BY created_at DESC").fetchall()
    return [row_to_dict(order) for order in orders]


@app.get("/orders/{order_id}")
def get_order(order_id: int):
    with get_connection() as db:
        order = db.execute("SELECT * FROM orders WHERE id = ?", (order_id,)).fetchone()
        if not order:
            raise HTTPException(status_code=404, detail="Order not found.")
        items = db.execute(
            """
            SELECT oi.quantity, oi.unit_price, mi.name, mi.category
            FROM order_items oi
            JOIN menu_items mi ON mi.id = oi.menu_item_id
            WHERE oi.order_id = ?
            """,
            (order_id,),
        ).fetchall()
    return {"order": row_to_dict(order), "items": [row_to_dict(item) for item in items]}


@app.patch("/orders/{order_id}")
def update_order_status(order_id: int, payload: OrderStatusUpdate):
    payment_status = payload.payment_status or ("paid" if payload.status == "paid" else None)

    with get_connection() as db:
        order = db.execute("SELECT * FROM orders WHERE id = ?", (order_id,)).fetchone()
        if not order:
            raise HTTPException(status_code=404, detail="Order not found.")

        if payment_status:
            db.execute(
                "UPDATE orders SET status = ?, payment_status = ? WHERE id = ?",
                (payload.status, payment_status, order_id),
            )
        else:
            db.execute("UPDATE orders SET status = ? WHERE id = ?", (payload.status, order_id))

        updated = db.execute("SELECT * FROM orders WHERE id = ?", (order_id,)).fetchone()

    return row_to_dict(updated)
