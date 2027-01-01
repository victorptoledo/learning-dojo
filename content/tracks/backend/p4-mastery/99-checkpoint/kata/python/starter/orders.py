"""The orders table: SQLite. Written for you."""

import sqlite3
from dataclasses import dataclass

from models import CheckoutRequest, OrderStatus

SCHEMA = """
create table orders (
    id integer primary key,
    customer_name text not null, -- the old column: the version in production still reads it
    customer text,               -- the new column: null in the rows from before the migration
    sku text not null,
    quantity integer not null,
    total_cents integer not null,
    status text not null,
    reason text
)
"""


@dataclass(frozen=True, slots=True)
class Order:
    id: int
    customer_name: str
    customer: str | None
    status: OrderStatus
    reason: str | None


class Orders:
    def __init__(self) -> None:
        self.connection = sqlite3.connect(":memory:", autocommit=True, check_same_thread=False)
        """Runs any SQL: `connection.execute(sql, parameters)`."""
        self.connection.execute(SCHEMA)

    def add(
        self,
        request: CheckoutRequest,
        customer_name: str,
        customer: str | None,
        status: OrderStatus,
    ) -> int:
        """Gives the id of the new order."""
        row = self.connection.execute(
            "insert into orders (customer_name, customer, sku, quantity, total_cents, status)"
            " values (?, ?, ?, ?, ?, ?) returning id",
            (customer_name, customer, request.sku, request.quantity, request.total_cents, status),
        ).fetchone()
        return row[0]

    def find(self, order_id: int) -> Order | None:
        row = self.connection.execute(
            "select id, customer_name, customer, status, reason from orders where id = ?",
            (order_id,),
        ).fetchone()
        return Order(row[0], row[1], row[2], OrderStatus(row[3]), row[4]) if row else None

    def set_status(self, order_id: int, status: OrderStatus, reason: str | None = None) -> None:
        self.connection.execute(
            "update orders set status = ?, reason = ? where id = ?", (status, reason, order_id)
        )
