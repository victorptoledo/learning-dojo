"""Masks personal data for callers without the pii:read scope."""

from collections.abc import Mapping, Set
from enum import Enum, auto
from typing import Any


class PiiKind(Enum):
    EMAIL = auto()
    PHONE = auto()
    NAME = auto()
    SECRET = auto()


def redact(
    record: Mapping[str, Any], classification: Mapping[str, PiiKind], scopes: Set[str]
) -> dict[str, Any]:
    """A new record without what the scopes do not allow to see."""
    raise NotImplementedError("todo ")
