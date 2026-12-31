from dataclasses import replace

from shop.warehouse.stock import StockItem, StockItems


class WarehouseService:
    """Looks after the shelves, and provides `warehouse.api.Stock`."""

    def __init__(self, items: StockItems) -> None:
        self._items = items

    def reserve(self, sku: str, quantity: int) -> bool:
        item = self._items.find(sku)
        if item is None or not 1 <= quantity <= item.on_hand:
            return False
        self._items.save(replace(item, on_hand=item.on_hand - quantity))
        return True

    def receive(self, sku: str, quantity: int) -> None:
        if quantity < 1:
            raise ValueError(f"bad quantity {quantity}")
        item = self._item(sku)
        self._items.save(replace(item, on_hand=item.on_hand + quantity))

    def pick_location(self, sku: str) -> str:
        return self._item(sku).bin

    def stock(self, sku: str) -> int:
        return self._item(sku).on_hand

    def _item(self, sku: str) -> StockItem:
        item = self._items.find(sku)
        if item is None:
            raise ValueError(f"unknown sku {sku}")
        return item
