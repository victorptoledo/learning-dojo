# Extract a Bounded Context (Go)

Two services share the same mutable `*catalog.Product` and its store `catalog.Repository`:

- `sales.Service` quotes, reprices and takes orders, and while taking an order it checks and
  lowers the stock on hand itself;
- `warehouse.Service` receives goods, says where to pick them, and reports stock.

Both write to the same object. Split them into two **bounded contexts**.

## The target design

| Where | Type | What it is |
| --- | --- | --- |
| `shop/sales` | `Product` | a struct: `SKU`, `Name`, `PriceCents`, `Discontinued` |
| | `Products` | an in-memory store made by `NewProducts()`: `Save(Product)`, `Find(sku) (Product, bool)` |
|  | `Service` | `NewService(products, stock)`: `Quote`, `Reprice`, `PlaceOrder` |
| `shop/sales` | `Stock` | the interface sales needs: `Reserve(sku string, quantity int) bool` |
| `shop/warehouse` | `StockItem` | a struct: `SKU`, `WeightGrams`, `Bin`, `OnHand` |
| | `StockItems` | an in-memory store made by `NewStockItems()`, with the same two operations |
|  | `Service` | `NewService(items)` satisfies `sales.Stock` without naming it: `Receive`, `PickLocation`, `Stock` |
| `shop/shop.go` | `New(legacy...)` | copies each legacy product into both stores and wires the contexts |

The relationship is **customer and supplier**: sales (downstream) says what it needs in an
interface of its own, and the warehouse meets it. In Go the consumer declares the interface, so
neither package imports the other, and only `shop` knows both. Neither context uses
`shop/catalog` any more; it stays as the legacy import format, read only by the package `shop`.
`catalog.Repository` may stay, unused, or go.

The rules (`Order` and `Quote` keep their shape):

- `Quote(sku, quantity)` is price × quantity; `Reprice(sku, priceCents)` changes the sales
  price only.
- `PlaceOrder(orderID, sku, quantity)`: an unknown sku or a quantity below 1 is an error; a
  discontinued product is the error `not for sale: <sku>`; then the stock is asked to reserve,
  and `false` is the error `out of stock: <sku>`. The order total is price × quantity.
- `Reserve(sku, quantity)` returns `false` (and changes nothing) for an unknown sku or when
  fewer are on hand, otherwise it lowers the count on hand. `Receive` raises it; the sku must
  be known and the quantity at least 1 (otherwise an error). `PickLocation` returns the bin,
  `Stock` the count on hand.

## What the grading tests check

- The graph: `shop/sales`, `shop/warehouse` and `shop/catalog` do not import each other.
- The two structs hold exactly the fields above.
- Every rule, through `shop.New` and through each context alone.
