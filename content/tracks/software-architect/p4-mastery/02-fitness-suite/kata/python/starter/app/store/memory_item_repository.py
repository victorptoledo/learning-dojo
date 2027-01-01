from app.core.item import Item
from app.core.item_repository import ItemRepository
from app.web.request_log import note


class MemoryItemRepository(ItemRepository):
    def __init__(self) -> None:
        self._items: dict[str, Item] = {}

    def find(self, item_id: str) -> Item | None:
        note(f"find {item_id}")
        return self._items.get(item_id)

    def save(self, item: Item) -> None:
        self._items[item.id] = item
