"""The orders, in memory. Written for you."""

from datetime import UTC, datetime, timedelta
from enum import StrEnum
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, StringConstraints
from pydantic.alias_generators import to_camel

SEED_DAY = datetime(2026, 3, 1, tzinfo=UTC)


class OrderStatus(StrEnum):
    PENDING = "PENDING"
    PAID = "PAID"
    SHIPPED = "SHIPPED"
    CANCELLED = "CANCELLED"


class CamelModel(BaseModel):
    """The names are `total_cents` in Python and `totalCents` in JSON."""

    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True, frozen=True)


class Order(CamelModel):
    """An order. Totals are in cents."""

    id: int
    customer: str
    status: OrderStatus
    total_cents: int
    created_at: datetime


class OrderRequest(CamelModel):
    """What a client sends to place an order."""

    customer: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]
    total_cents: int = Field(gt=0)


class OrderNotFound(Exception):
    def __init__(self, order_id: int) -> None:
        super().__init__(f"order {order_id} does not exist")


class OrderNotCancellable(Exception):
    def __init__(self, order_id: int, status: OrderStatus) -> None:
        super().__init__(f"order {order_id} is {status} and can no longer be cancelled")


class InvalidParameter(Exception):
    """A query parameter with a value the API does not accept."""

    def __init__(self, parameter: str, message: str) -> None:
        super().__init__(message)
        self.parameter = parameter


class OrderStore:
    """Seeded with 30 orders (ids 1 to 30) of customers cust-1 to cust-3, in every status,
    created on 2026-03-01 in a shuffled order."""

    def __init__(self) -> None:
        statuses = list(OrderStatus)
        self._orders = {
            i: Order(
                id=i,
                customer=f"cust-{i % 3 + 1}",
                status=statuses[i % 4],
                total_cents=1000 + i % 5 * 500,
                created_at=SEED_DAY + timedelta(hours=i * 11 % 30),
            )
            for i in range(1, 31)
        }

    def all(self) -> list[Order]:
        """Every order, by id. Filtering, sorting and paging are the API's job."""
        return list(self._orders.values())

    def find(self, order_id: int) -> Order:
        if order_id not in self._orders:
            raise OrderNotFound(order_id)
        return self._orders[order_id]

    def place(self, request: OrderRequest) -> Order:
        order = Order(
            id=len(self._orders) + 1,
            customer=request.customer,
            status=OrderStatus.PENDING,
            total_cents=request.total_cents,
            created_at=datetime.now(UTC).replace(microsecond=0),
        )
        self._orders[order.id] = order
        return order

    def cancel(self, order_id: int) -> Order:
        """Cancels a pending or paid order; cancelling a cancelled order changes nothing."""
        order = self.find(order_id)
        if order.status is OrderStatus.SHIPPED:
            raise OrderNotCancellable(order_id, order.status)
        self._orders[order_id] = order.model_copy(update={"status": OrderStatus.CANCELLED})
        return self._orders[order_id]
