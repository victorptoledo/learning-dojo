from store.catalog.api import ProductView
from store.catalog.internal.product_table import ProductTable


class CatalogService:
    """Provides the catalogue's api over its own table."""

    def __init__(self, table: ProductTable) -> None:
        self._table = table

    def product(self, sku: str) -> ProductView | None:
        row = self._table.find(sku)
        if row is None:
            return None
        return ProductView(row.sku, row.title, row.price_cents, row.weight_grams)
