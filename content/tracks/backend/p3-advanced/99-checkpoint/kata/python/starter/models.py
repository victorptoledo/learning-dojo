"""What the API stores and shows. Written for you."""

from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field
from pydantic.alias_generators import to_camel


@dataclass(frozen=True, slots=True)
class Account:
    """A bank account. Only the nickname is the client's to change; the rest belongs to the bank."""

    id: int
    owner: str
    """The user who owns the account (the X-User that the gateway sends)."""
    nickname: str
    currency: str
    balance_cents: int
    overdraft_limit_cents: int


@dataclass(frozen=True, slots=True)
class RateQuote:
    """A rate, and whether it is an old one because the rates service could not answer."""

    rate: Decimal
    stale: bool


class CamelModel(BaseModel):
    """The names are `balance_cents` in Python and `balanceCents` in JSON."""

    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True, frozen=True)


class AccountUpdate(CamelModel):
    """The only thing a client may change on an account."""

    nickname: Annotated[str, Field(max_length=40, pattern=r"\S")]


class AccountView(CamelModel):
    """What a client sees of an account: not the owner, not the overdraft limit."""

    id: int
    nickname: str
    currency: str
    balance_cents: int


class EntryView(CamelModel):
    """One line of a statement; the amount is in cents, negative for money going out."""

    id: int
    booked_on: date
    description: str
    amount: int


class BalanceView(CamelModel):
    """The balance converted to `currency`; stale when it was converted with an old rate."""

    currency: str
    amount_cents: int
    stale: bool


class SloReport(CamelModel):
    """The availability over the window, and what it means for the error budget."""

    total: int
    good: int
    availability: float
    burn_rate: float
    budget_remaining: float
    paging: bool
