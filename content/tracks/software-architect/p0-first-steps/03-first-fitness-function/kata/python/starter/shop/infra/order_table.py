from dataclasses import dataclass


@dataclass(frozen=True)
class OrderRow:
    """The shape the order table stores. Do not change it."""

    id: str
    line_count: int
    total_euro_cents: int


class OrderTable:
    """An in-memory stand-in for the orders table. Do not change it."""

    def __init__(self) -> None:
        self._rows: list[OrderRow] = []

    def insert(self, row: OrderRow) -> None:
        if self.find(row.id) is not None:
            raise ValueError(f"duplicate order {row.id}")
        self._rows.append(row)

    def find(self, order_id: str) -> OrderRow | None:
        return next((row for row in self._rows if row.id == order_id), None)

    def all(self) -> list[OrderRow]:
        return list(self._rows)
