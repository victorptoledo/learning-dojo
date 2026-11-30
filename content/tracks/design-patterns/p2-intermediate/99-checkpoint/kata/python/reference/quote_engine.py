from collections.abc import Callable, Sequence
from types import TracebackType

from pricing_steps import PricingStep
from quote import Quote
from quote_request import QuoteRequest

type QuoteListener = Callable[[QuoteRequest, Quote], None]


class Subscription:
    """Returned by `QuoteEngine.subscribe`; closing it (or leaving its `with` block) stops the
    notifications."""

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
    """Runs the pricing steps in order and tells the listeners. Knows no rule and no listener
    by name."""

    def __init__(self, steps: Sequence[PricingStep]) -> None:
        self._steps = tuple(steps)
        self._listeners: list[QuoteListener] = []
        self._failed = 0

    def quote(self, request: QuoteRequest) -> Quote:
        quote = Quote(request.customer, request.quantity * request.unit_cents)
        for step in self._steps:
            quote = step(request, quote)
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
        """How many listener calls raised. A failing listener never breaks a quote or the
        others."""
        return self._failed
