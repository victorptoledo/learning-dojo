# Extract a Bounded Context (Python)

Two services share the same mutable `shop.catalog.product.Product` and its store
`ProductRepository`:

- `sales.service.SalesService` quotes, reprices and takes orders, and while taking an order it
  checks and lowers the stock on hand itself;
- `warehouse.service.WarehouseService` receives goods, says where to pick them, and reports
  stock.

Both write to the same object. Split them into two **bounded contexts**.

## The target design

| Where | Type | What it is |
| --- | --- | --- |
| `shop/sales/products.py` | `Product` | a frozen dataclass `(sku, name, price_cents, discontinued)` |
| | `Products` | an in-memory store: `save(product)`, `find(sku) -> Product \| None` |
| `shop/sales/service.py` | `SalesService` | `SalesService(products, stock)`: `quote`, `reprice`, `place_order` |
| `shop/warehouse/api.py` | `Stock` | the published `Protocol`: `reserve(sku, quantity) -> bool` |
| `shop/warehouse/stock.py` | `StockItem` | a frozen dataclass `(sku, weight_grams, bin, on_hand)` |
| | `StockItems` | an in-memory store, with the same two operations |
| `shop/warehouse/service.py` | `WarehouseService` | `WarehouseService(items)` provides `Stock`: `receive`, `pick_location`, `stock` |
| `shop/app.py` | `create(legacy)` | copies each legacy product into both stores and wires the contexts |

The relationship is **customer and supplier**: sales (downstream) uses only
`shop.warehouse.api`; the warehouse knows nothing of sales. Neither context uses `shop.catalog`
any more; it stays as the legacy import format, read only by `shop/app.py`. `ProductRepository`
may stay, unused, or go.

The rules (`Order` and `Quote` keep their shape):

- `quote(sku, quantity)` is price × quantity; `reprice(sku, price_cents)` changes the sales
  price only.
- `place_order(order_id, sku, quantity)`: an unknown sku or a quantity below 1 raises
  `ValueError`; a discontinued product raises `RuntimeError("not for sale: <sku>")`; then the
  stock is asked to reserve, and `False` raises `RuntimeError("out of stock: <sku>")`. The
  order total is price × quantity.
- `reserve(sku, quantity)` returns `False` (and changes nothing) for an unknown sku or when
  fewer are on hand, otherwise it lowers the count on hand. `receive` raises it; the sku must
  be known and the quantity at least 1 (`ValueError`). `pick_location` returns the bin, `stock`
  the count on hand.

## What the grading tests check

- The graph: sales uses nothing in `shop.catalog` and nothing of the warehouse outside its
  `api`; the warehouse uses nothing in `shop.sales` or `shop.catalog`.
- The two dataclasses hold exactly the fields above.
- Every rule, through `create` and through each context alone.
