from shop.catalog.product import Product, ProductRepository


class WarehouseService:
    def __init__(self, products: ProductRepository) -> None:
        self._products = products

    def receive(self, sku: str, quantity: int) -> None:
        if quantity < 1:
            raise ValueError(f"bad quantity {quantity}")
        self._product(sku).stock_on_hand += quantity

    def pick_location(self, sku: str) -> str:
        return self._product(sku).bin_location

    def stock(self, sku: str) -> int:
        return self._product(sku).stock_on_hand

    def _product(self, sku: str) -> Product:
        product = self._products.find(sku)
        if product is None:
            raise ValueError(f"unknown sku {sku}")
        return product
