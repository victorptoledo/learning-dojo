import threading

from lease import StaleTokenError


class FencedStore:
    """Storage that rejects writes from holders whose token has been superseded."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._data: dict[str, str] = {}
        self._highest = 0

    def write(self, key: str, value: str, token: int) -> None:
        with self._lock:
            if token < self._highest:
                raise StaleTokenError(f"token {token} is older than {self._highest}")
            self._highest = token
            self._data[key] = value

    def read(self, key: str) -> str | None:
        with self._lock:
            return self._data.get(key)

    def highest_token(self) -> int:
        """The highest token seen (0 before any write)."""
        with self._lock:
            return self._highest
