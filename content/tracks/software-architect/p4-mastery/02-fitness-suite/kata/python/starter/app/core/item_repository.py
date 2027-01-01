from typing import Protocol

from app.core.item import Item


class ItemRepository(Protocol):
    def find(self, item_id: str) -> Item | None: ...

    def save(self, item: Item) -> None: ...
