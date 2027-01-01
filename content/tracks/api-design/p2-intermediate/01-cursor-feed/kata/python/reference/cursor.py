"""Where a page ended. Clients see it only as an opaque base64url string."""

import base64
from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Self

from events import Event, InvalidCursor

VERSION = "v1"


@dataclass(frozen=True)
class Cursor:
    """The sort key of a page's last event, plus the filter it was issued for."""

    occurred_at: datetime
    id: int
    type: str | None

    @classmethod
    def after(cls, last: Event, type: str | None) -> Self:
        return cls(last.occurred_at, last.id, type)

    def encode(self) -> str:
        raw = "|".join((VERSION, self.occurred_at.isoformat(), str(self.id), self.type or ""))
        return base64.urlsafe_b64encode(raw.encode()).decode().rstrip("=")

    @classmethod
    def decode(cls, encoded: str, expected_type: str | None) -> Self:
        try:
            padded = encoded + "=" * (-len(encoded) % 4)
            version, time, id, type = base64.urlsafe_b64decode(padded).decode().split("|")
            cursor = cls(datetime.fromisoformat(time).astimezone(UTC), int(id), type or None)
        except ValueError:
            raise InvalidCursor("the cursor is not one this API issued") from None
        if version != VERSION:
            raise InvalidCursor("the cursor is not one this API issued")
        if cursor.type != expected_type:
            raise InvalidCursor("the cursor was issued for a different filter")
        return cursor
