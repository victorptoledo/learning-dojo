from dataclasses import dataclass, replace
from decimal import Decimal


class InsufficientFunds(Exception):
    """The account cannot pay this much."""


class RateUnavailable(Exception):
    """No exchange rate is known for a pair of currencies."""


@dataclass(frozen=True)
class Account:
    """A bank account as a value: changes give a new account."""

    account_id: str
    currency: str
    balance_cents: int

    def withdraw(self, cents: int) -> "Account":
        if cents > self.balance_cents:
            raise InsufficientFunds(f"insufficient funds in {self.account_id}")
        return replace(self, balance_cents=self.balance_cents - cents)

    def deposit(self, cents: int) -> "Account":
        return replace(self, balance_cents=self.balance_cents + cents)


@dataclass(frozen=True)
class Transfer:
    """What a completed transfer did."""

    from_id: str
    to_id: str
    debited_cents: int
    credited_cents: int
    rate: Decimal
