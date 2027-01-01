"""The composition root."""

from collections.abc import Iterable
from dataclasses import dataclass

from shop.catalog.product import Product as LegacyProduct
from shop.catalog.product import ProductRepository
from shop.sales.service import SalesService
from shop.warehouse.service import WarehouseService


@dataclass(frozen=True)
class Shop:
    """The wired shop. Do not change it."""

    sales: SalesService
    warehouse: WarehouseService


def create(legacy: Iterable[LegacyProduct]) -> Shop:
    repository = ProductRepository()
    for product in legacy:
        repository.save(product)
    return Shop(SalesService(repository), WarehouseService(repository))
