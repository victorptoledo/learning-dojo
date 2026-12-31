from collections.abc import Collection
from dataclasses import dataclass


@dataclass(frozen=True)
class Cert:
    subject: str
    issuer: str
    key: str
    signed_by: str
    names: tuple[str, ...] = ()
    not_before: float = 0
    not_after: float = 10**10
    is_ca: bool = False


def matches(pattern: str, host: str) -> bool:
    raise NotImplementedError("todo")


def check(chain: list[Cert], host: str, now: float, trusted: Collection[Cert]) -> str:
    raise NotImplementedError("todo")


def days_left(chain: list[Cert], now: float) -> int:
    raise NotImplementedError("todo")
