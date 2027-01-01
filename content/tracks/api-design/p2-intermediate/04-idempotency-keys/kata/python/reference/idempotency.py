"""Makes a non-idempotent operation safe to retry: the first request with a key runs, later
requests with the same key get the first answer again."""

import threading
from collections.abc import Callable, Hashable
from dataclasses import dataclass, replace
from datetime import datetime, timedelta

from payments import KeyMissing, KeyReused, Reply, RequestInProgress, Ticker

KEPT_FOR = timedelta(hours=24)
REPLAYED = "Idempotent-Replayed"


@dataclass
class _Slot:
    """One key: the fingerprint of its request, when it was first used, and its reply once done."""

    fingerprint: Hashable
    first_used: datetime
    reply: Reply | None = None


class Idempotency:
    """Safe to use from several threads."""

    def __init__(self, ticker: Ticker) -> None:
        self._ticker = ticker
        self._slots: dict[tuple[str, str], _Slot] = {}
        self._lock = threading.Lock()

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
        if key is None or not key.strip():
            raise KeyMissing
        mine = _Slot((operation, request), self._ticker.now())
        with self._lock:
            slot = self._slots.get((client, key))
            if slot is None or mine.first_used >= slot.first_used + KEPT_FOR:
                slot = self._slots[client, key] = mine
        if slot is mine:
            return self._run((client, key), mine, action)
        if slot.fingerprint != mine.fingerprint:
            raise KeyReused(key)
        if slot.reply is None:
            raise RequestInProgress(key)
        return replace(slot.reply, headers={**slot.reply.headers, REPLAYED: "true"})

    def _run(self, id: tuple[str, str], mine: _Slot, action: Callable[[], Reply]) -> Reply:
        try:
            reply = action()
        except BaseException:
            self._forget(id, mine)  # nothing happened: let the client retry
            raise
        if reply.status >= 500:
            self._forget(id, mine)
        else:
            mine.reply = reply
        return reply

    def _forget(self, id: tuple[str, str], mine: _Slot) -> None:
        with self._lock:
            if self._slots.get(id) is mine:
                del self._slots[id]
