from dataclasses import dataclass


@dataclass(frozen=True)
class Customer:
    """A customer: name, ISO country code, whether the account is active and how many orders it
    placed."""

    name: str
    country: str
    active: bool
    orders: int
