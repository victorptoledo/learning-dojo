from dataclasses import replace

from shop.sales.documents import Order, Quote
from shop.sales.products import Product, Products
from shop.warehouse.api import Stock


class SalesService:
    def __init__(self, products: Products, stock: Stock) -> None:
        self._products = products
        self._stock = stock

    def quote(self, sku: str, quantity: int) -> Quote:
        return Quote(sku, quantity, self._product(sku).price_cents * quantity)

    def reprice(self, sku: str, price_cents: int) -> None:
        self._products.save(replace(self._product(sku), price_cents=price_cents))

    def place_order(self, order_id: str, sku: str, quantity: int) -> Order:
        if quantity < 1:
            raise ValueError(f"bad quantity {quantity}")
        product = self._product(sku)
        if product.discontinued:
            raise RuntimeError(f"not for sale: {sku}")
        if not self._stock.reserve(sku, quantity):
            raise RuntimeError(f"out of stock: {sku}")
        return Order(order_id, sku, quantity, product.price_cents * quantity)

    def _product(self, sku: str) -> Product:
        product = self._products.find(sku)
        if product is None:
            raise ValueError(f"unknown sku {sku}")
        return product
