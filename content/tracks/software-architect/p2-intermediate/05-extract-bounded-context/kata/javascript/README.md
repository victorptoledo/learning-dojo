# Extract a Bounded Context (TypeScript)

Two services share the same mutable `Product` of `shop/catalog/product.ts` and its store
`ProductRepository`:

- `SalesService` in `shop/sales` quotes, reprices and takes orders, and while taking an order
  it checks and lowers the stock on hand itself;
- `WarehouseService` in `shop/warehouse` receives goods, says where to pick them, and reports
  stock.

Both write to the same object. Split them into two **bounded contexts**.

## The target design

| Where | Type | What it is |
| --- | --- | --- |
| `shop/sales/products.ts` | `Product` | a readonly interface: `sku`, `name`, `priceCents`, `discontinued` |
| | `Products` | an in-memory store: `save(product)`, `find(sku): Product \| undefined` |
| `shop/sales/salesService.ts` | `SalesService` | `new SalesService(products, stock)`: `quote`, `reprice`, `placeOrder` |
| `shop/warehouse/api/stock.ts` | `Stock` | the published interface: `reserve(sku, quantity): boolean` |
| `shop/warehouse/stockItems.ts` | `StockItem` | a readonly interface: `sku`, `weightGrams`, `bin`, `onHand` |
| | `StockItems` | an in-memory store, with the same two operations |
| `shop/warehouse/warehouseService.ts` | `WarehouseService` | `new WarehouseService(items)` implements `Stock`: `receive`, `pickLocation`, `stock` |
| `shop/app.ts` | `createShop(legacy)` | copies each legacy product into both stores and wires the contexts |

The relationship is **customer and supplier**: sales (downstream) uses only
`shop/warehouse/api`; the warehouse knows nothing of sales. Neither context uses `shop/catalog`
any more; it stays as the legacy import format, read only by `shop/app.ts`. `ProductRepository`
may stay, unused, or go.

The rules (`Order` and `Quote` keep their shape):

- `quote(sku, quantity)` is price × quantity; `reprice(sku, priceCents)` changes the sales
  price only.
- `placeOrder(orderId, sku, quantity)`: an unknown sku or a quantity below 1 throws a
  `RangeError`; a discontinued product throws `Error("not for sale: <sku>")`; then the stock is
  asked to reserve, and `false` throws `Error("out of stock: <sku>")`. The order total is price
  × quantity.
- `reserve(sku, quantity)` returns `false` (and changes nothing) for an unknown sku or when
  fewer are on hand, otherwise it lowers the count on hand. `receive` raises it; the sku must
  be known and the quantity at least 1 (`RangeError`). `pickLocation` returns the bin, `stock`
  the count on hand.

## What the grading tests check

- The graph: sales uses nothing in `shop/catalog` and nothing of the warehouse outside its
  `api`; the warehouse uses nothing in `shop/sales` or `shop/catalog`.
- Every rule, through `createShop` and through each context alone.
