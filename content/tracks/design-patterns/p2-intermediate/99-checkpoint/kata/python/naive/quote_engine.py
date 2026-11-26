from collections.abc import Callable, Sequence
from types import TracebackType

from outbox import AuditLog
from pricing_steps import PricingStep
from quote import Quote
from quote_request import QuoteRequest

type QuoteListener = Callable[[QuoteRequest, Quote], None]


class Subscription:
    def __init__(self, close: Callable[[], None]) -> None:
        self._close = close

    def close(self) -> None:
        self._close()

    def __enter__(self) -> "Subscription":
        return self

    def __exit__(self, kind: type[BaseException] | None, error: BaseException | None,
                 trace: TracebackType | None) -> None:
        self.close()


class QuoteEngine:
    """Naive: the rules are steps and the listeners are observers, but the engine also takes the
    audit log "for convenience" and writes to it itself. The structure tests must catch it."""

    def __init__(self, steps: Sequence[PricingStep], audit: AuditLog | None = None) -> None:
        self._steps = tuple(steps)
        self._audit = audit
        self._listeners: list[QuoteListener] = []
        self._failed = 0

    def quote(self, request: QuoteRequest) -> Quote:
        quote = Quote(request.customer, request.quantity * request.unit_cents)
        for step in self._steps:
            quote = step(request, quote)
        if self._audit is not None:
            self._audit.record(f"{request.customer} {request.product} x{request.quantity} = {quote.cents}")
        for listener in list(self._listeners):
            try:
                listener(request, quote)
            except Exception:
                self._failed += 1
        return quote

    def subscribe(self, listener: QuoteListener) -> Subscription:
        self._listeners.append(listener)
        return Subscription(lambda: self._listeners.remove(listener))

    @property
    def failed_notifications(self) -> int:
        return self._failed
