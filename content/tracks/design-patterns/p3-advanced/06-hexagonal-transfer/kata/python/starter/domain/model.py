class Account:
    """A bank account. Anyone can change its balance at any time."""

    def __init__(self, account_id: str, currency: str, balance_cents: int) -> None:
        self.account_id = account_id
        self.currency = currency
        self.balance_cents = balance_cents


class InsufficientFunds(Exception):
    """The account cannot pay this much."""


class RateUnavailable(Exception):
    """No exchange rate is known for a pair of currencies."""
