class OrderStore:
    """Remembers how heavy each order is."""

    def __init__(self) -> None:
        self._weights: dict[str, int] = {}

    def record(self, order_id: str, weight_grams: int) -> None:
        self._weights[order_id] = weight_grams

    def weight_of(self, order_id: str) -> int:
        if order_id not in self._weights:
            raise ValueError(f"unknown order {order_id}")
        return self._weights[order_id]
