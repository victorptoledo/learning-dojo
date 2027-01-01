"""The state of a saga, and the place where it survives a crash. Written for you."""

import uuid
from dataclasses import dataclass, field, replace
from enum import Enum, auto

from models import CheckoutRequest


class SagaStep(Enum):
    """RESERVING, CHARGING and SHIPPING mean "this step is next (or was running when the process
    died)". COMPENSATING means that a step failed and the earlier ones are being undone."""

    RESERVING = auto()
    CHARGING = auto()
    SHIPPING = auto()
    DONE = auto()
    COMPENSATING = auto()
    COMPENSATED = auto()

    @property
    def finished(self) -> bool:
        return self in (SagaStep.DONE, SagaStep.COMPENSATED)


@dataclass(frozen=True, slots=True)
class Saga:
    order_id: int
    request: CheckoutRequest
    step: SagaStep = SagaStep.RESERVING
    failed_at: SagaStep | None = None
    """The step that failed, once the saga is compensating."""
    reason: str | None = None
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    """Also the idempotency key for every remote service."""

    def move_to(self, step: SagaStep) -> Saga:
        return replace(self, step=step)

    def fail(self, reason: str) -> Saga:
        """The current step failed for a business reason: undo the steps before it."""
        return replace(self, step=SagaStep.COMPENSATING, failed_at=self.step, reason=reason)


class SagaStore:
    """Stands for the table of sagas: every method is one short transaction."""

    def __init__(self) -> None:
        self._sagas: dict[str, Saga] = {}

    def save(self, saga: Saga) -> None:
        """Inserts the saga, or replaces the one with the same id."""
        self._sagas[saga.id] = saga

    def get(self, saga_id: str) -> Saga:
        """The saga, or a KeyError."""
        return self._sagas[saga_id]

    def all(self) -> list[Saga]:
        return list(self._sagas.values())
