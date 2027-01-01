"""The messages to and from the suppliers. Do not change it."""

from collections.abc import Callable
from dataclasses import dataclass
from enum import StrEnum

from travel.domain.leg import Leg


class Action(StrEnum):
    RESERVE = "reserve"
    RELEASE = "release"


@dataclass(frozen=True)
class SupplierCommand:
    """A command to one supplier: reserve or release the trip's leg."""

    action: Action
    trip_id: str
    leg: Leg


@dataclass(frozen=True)
class SupplierReply:
    """A supplier's answer to a reserve command, delivered at least once.

    The same message (same `message_id`) can arrive twice. `detail` is the confirmation code
    when `reserved` is true, and the reason otherwise.
    """

    message_id: str
    trip_id: str
    leg: Leg
    reserved: bool
    detail: str


type CommandBus = Callable[[SupplierCommand], None]
"""The channel to the suppliers."""

type DeadLetterChannel = Callable[[SupplierReply, str], None]
"""Where replies that cannot be processed go, with a reason, so a person can look at them."""
