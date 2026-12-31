from store.shipping.api import Shipment


class ShippingService:
    """Picks a carrier by weight."""

    def __init__(self) -> None:
        self._shipments: list[Shipment] = []

    def ship(self, order_id: str, weight_grams: int) -> Shipment:
        if weight_grams <= 2000:
            shipment = Shipment(order_id, "letter", 450)
        elif weight_grams <= 20_000:
            shipment = Shipment(order_id, "parcel", 900)
        else:
            shipment = Shipment(order_id, "freight", 4000)
        self._shipments.append(shipment)
        return shipment

    def shipments(self) -> list[Shipment]:
        return list(self._shipments)
