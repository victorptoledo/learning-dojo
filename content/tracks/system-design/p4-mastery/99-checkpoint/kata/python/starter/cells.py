from dataclasses import dataclass
from enum import Enum, auto
from typing import Protocol


class Priority(Enum):
    """How much a request matters when capacity is short."""

    CRITICAL = auto()
    NORMAL = auto()
    BATCH = auto()


class Outcome(Enum):
    SERVED = auto()
    """A cell of the tenant's shard answered."""
    SHED = auto()
    """Dropped on purpose to protect a shard that is short of cells."""
    UNAVAILABLE = auto()
    """No cell of the tenant's shard could answer."""


@dataclass(frozen=True, slots=True)
class Request:
    tenant: str
    priority: Priority
    body: str


@dataclass(frozen=True, slots=True)
class Response:
    """The result of routing one request; cell and body are None unless it was served."""

    outcome: Outcome
    cell: str | None = None
    body: str | None = None


@dataclass(frozen=True, slots=True)
class CellMap:
    """What the control plane publishes: the version only goes up."""

    version: int
    cells: tuple[str, ...]
    shard_size: int


class CellDownError(Exception):
    """A cell could not serve (it crashed, timed out or refused the connection)."""


class ControlPlaneDownError(Exception):
    """The control plane cannot answer right now."""


class Cell(Protocol):
    """A full, independent copy of the service serving part of the tenants."""

    def handle(self, request: Request) -> str:
        """The response body, or CellDownError."""
        ...

    def ping(self) -> bool:
        """True when the cell says it is healthy. May raise CellDownError."""
        ...


class ControlPlane(Protocol):
    """The service that publishes cell maps. It is not on the request path."""

    def latest(self) -> CellMap:
        """The newest map it has, or ControlPlaneDownError."""
        ...
