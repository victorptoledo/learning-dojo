from shop.catalog.product import Product, ProductRepository
from shop.sales.documents import Order, Quote


class SalesService:
    def __init__(self, products: ProductRepository) -> None:
        self._products = products

    def quote(self, sku: str, quantity: int) -> Quote:
        return Quote(sku, quantity, self._product(sku).price_cents * quantity)

    def reprice(self, sku: str, price_cents: int) -> None:
        self._product(sku).price_cents = price_cents

    def place_order(self, order_id: str, sku: str, quantity: int) -> Order:
        if quantity < 1:
            raise ValueError(f"bad quantity {quantity}")
        product = self._product(sku)
        if product.discontinued:
            raise RuntimeError(f"not for sale: {sku}")
        if product.stock_on_hand < quantity:
            raise RuntimeError(f"out of stock: {sku}")
        product.stock_on_hand -= quantity
        return Order(order_id, sku, quantity, product.price_cents * quantity)

    def _product(self, sku: str) -> Product:
        product = self._products.find(sku)
        if product is None:
            raise ValueError(f"unknown sku {sku}")
        return product
