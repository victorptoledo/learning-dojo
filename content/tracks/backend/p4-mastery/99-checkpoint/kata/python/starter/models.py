"""What a checkout gets and gives. Written for you."""

from enum import StrEnum
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, StringConstraints
from pydantic.alias_generators import to_camel


class OrderStatus(StrEnum):
    PENDING = "PENDING"
    CONFIRMED = "CONFIRMED"
    CANCELLED = "CANCELLED"


class CamelModel(BaseModel):
    """The names are `total_cents` in Python and `totalCents` in JSON."""

    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True, frozen=True)


type Text = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]


class CheckoutRequest(CamelModel):
    """The body of POST /checkout."""

    customer_name: Text
    sku: Text
    quantity: Annotated[int, Field(gt=0)]
    total_cents: Annotated[int, Field(gt=0)]
    address: Text


class CheckoutResult(CamelModel):
    """The path is "saga" or "legacy": which implementation served the checkout."""

    order_id: int
    status: OrderStatus
    reason: str | None
    path: str


class OrderView(CamelModel):
    id: int
    customer: str
    status: OrderStatus
    reason: str | None
