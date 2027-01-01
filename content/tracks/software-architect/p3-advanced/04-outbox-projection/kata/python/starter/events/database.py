"""A tiny transactional database with two tables. Do not change it."""

from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass

from events.messages import OrderRow, OutboxMessage


@dataclass
class Transaction:
    """The working copies of the tables inside one transaction."""

    orders: dict[str, OrderRow]
    outbox: list[OutboxMessage]


class Database:
    def __init__(self) -> None:
        self._orders: dict[str, OrderRow] = {}
        self._outbox: list[OutboxMessage] = []

    @contextmanager
    def transaction(self) -> Iterator[Transaction]:
        """Commits when the block ends normally; an exception throws every change away."""
        tx = Transaction(dict(self._orders), list(self._outbox))
        yield tx
        self._orders, self._outbox = tx.orders, tx.outbox

    def orders(self) -> dict[str, OrderRow]:
        """A copy of the committed orders."""
        return dict(self._orders)

    def outbox(self) -> list[OutboxMessage]:
        """A copy of the committed outbox, oldest first."""
        return list(self._outbox)
