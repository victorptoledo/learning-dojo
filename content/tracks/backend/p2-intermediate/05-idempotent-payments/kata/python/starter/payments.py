"""Payments and what can go wrong with them. Written for you."""

from dataclasses import dataclass
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, StringConstraints
from pydantic.alias_generators import to_camel


class CamelModel(BaseModel):
    """The names are `amount_cents` in Python and `amountCents` in JSON."""

    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True, frozen=True)


class PaymentRequest(CamelModel):
    """The body of POST /payments."""

    account: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]
    amount_cents: Annotated[int, Field(gt=0)]

    @property
    def fingerprint(self) -> str:
        """Two requests are "the same" when this is equal."""
        return f"{self.account}:{self.amount_cents}"


class Payment(CamelModel):
    id: int
    account: str
    amount_cents: int
    charge_id: str


@dataclass(frozen=True, slots=True)
class Outcome:
    """The payment, and whether it was made by an earlier request."""

    payment: Payment
    replayed: bool


class PaymentError(Exception):
    """An error with the status of its answer."""

    status = 400


class Declined(PaymentError):
    """The gateway raises it, and so does `pay`."""

    status = 402


class InProgress(PaymentError):
    status = 409

    def __init__(self) -> None:
        super().__init__("a request with this Idempotency-Key is still in progress")


class KeyReused(PaymentError):
    status = 422

    def __init__(self) -> None:
        super().__init__("this Idempotency-Key was used for a different request")
