"""Makes a non-idempotent operation safe to retry: the first request with a key runs, later
requests with the same key get the first answer again."""

from collections.abc import Callable, Hashable
from datetime import timedelta

from payments import Reply, Ticker

KEPT_FOR = timedelta(hours=24)
REPLAYED = "Idempotent-Replayed"


class Idempotency:
    """Safe to use from several threads."""

    def __init__(self, ticker: Ticker) -> None:
        self._ticker = ticker

    def execute(
        self,
        client: str,
        key: str | None,
        operation: str,
        request: Hashable,
        action: Callable[[], Reply],
    ) -> Reply:
        """Runs `action` at most once per client and key.

        client: who is calling (X-Api-Key); keys of different clients never clash.
        key: the Idempotency-Key header, or None when the client sent none.
        operation: the method and path, for example "POST /payments".
        request: the request body, which compares by value.
        """
        raise NotImplementedError("todo ")
