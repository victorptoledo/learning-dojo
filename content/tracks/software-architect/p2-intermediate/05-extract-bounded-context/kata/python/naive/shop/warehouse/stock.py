from dataclasses import dataclass


@dataclass(frozen=True)
class StockItem:
    """A product as the warehouse sees it: something with a weight, a place and a count."""

    sku: str
    weight_grams: int
    bin: str
    on_hand: int


class StockItems:
    """The warehouse's own store."""

    def __init__(self) -> None:
        self._items: dict[str, StockItem] = {}

    def save(self, item: StockItem) -> None:
        self._items[item.sku] = item

    def find(self, sku: str) -> StockItem | None:
        return self._items.get(sku)
