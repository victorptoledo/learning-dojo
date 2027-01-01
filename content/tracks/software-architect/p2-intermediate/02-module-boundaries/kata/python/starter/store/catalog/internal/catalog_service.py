from store.catalog.api import ProductView
from store.catalog.internal.product_table import ProductTable


class CatalogService:
    """Provides the catalogue's api over its own table."""

    def __init__(self, table: ProductTable) -> None:
        self._table = table

    def product(self, sku: str) -> ProductView | None:
        row = self._table.find(sku)
        return None if row is None else ProductView.of(row)
