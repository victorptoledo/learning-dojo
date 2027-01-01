"""Masks personal data for callers without the pii:read scope."""

import re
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
    if "pii:read" in scopes:
        return dict(record)
    return {
        field: value if value is None or field not in classification else _mask(kind, str(value))
        for field, value in record.items()
        if (kind := classification.get(field)) is not PiiKind.SECRET or value is None
    }


def _mask(kind: PiiKind, value: str) -> str:
    match kind:
        case PiiKind.EMAIL:
            at = value.find("@")
            return f"{value[0]}***{value[at:]}" if at > 0 else "***"
        case PiiKind.PHONE:
            digits = re.sub(r"\D", "", value)
            return f"***{digits[-4:]}" if len(digits) >= 4 else "***"
        case PiiKind.NAME:
            return f"{value.strip()[0]}." if value.strip() else "***"
        case PiiKind.SECRET:
            raise ValueError("a secret is removed, not masked")
