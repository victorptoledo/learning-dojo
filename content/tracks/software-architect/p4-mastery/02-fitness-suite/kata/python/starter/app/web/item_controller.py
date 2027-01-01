from app.store.memory_item_repository import MemoryItemRepository


class ItemController:
    def __init__(self) -> None:
        self._repository = MemoryItemRepository()

    def get(self, item_id: str) -> str:
        item = self._repository.find(item_id)
        return item.name if item else "404"
