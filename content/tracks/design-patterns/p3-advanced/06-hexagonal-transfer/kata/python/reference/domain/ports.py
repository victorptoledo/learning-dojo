"""The driven ports: what the transfer use case needs from the world, in its own terms."""

from collections.abc import Callable
from decimal import Decimal
from typing import Protocol, runtime_checkable

from domain.model import Account, Transfer


@runtime_checkable
class Accounts(Protocol):
    """Where accounts live (the repository)."""

    def find(self, account_id: str) -> Account | None: ...

    def save(self, account: Account) -> None: ...


@runtime_checkable
class ExchangeRates(Protocol):
    """How many units of `target` one unit of `source` buys; raises RateUnavailable."""

    def rate(self, source: str, target: str) -> Decimal: ...


@runtime_checkable
class Transactions(Protocol):
    """The unit of work: everything saved inside `work` commits together or not at all."""

    def in_transaction[T](self, work: Callable[[], T]) -> T: ...


@runtime_checkable
class TransferLog(Protocol):
    """Told about every committed transfer."""

    def record(self, transfer: Transfer) -> None: ...
