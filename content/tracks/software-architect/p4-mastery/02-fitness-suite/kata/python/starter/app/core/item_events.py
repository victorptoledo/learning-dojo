from typing import Protocol

from app.core.item import Item


class ItemEvents(Protocol):
    def saved(self, item: Item) -> None: ...
