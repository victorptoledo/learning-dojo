# Extract a Bounded Context (C#)

Two services share the same mutable `Dojo.Shop.Catalog.Product` and its store
`ProductRepository`:

- `Sales.SalesService` quotes, reprices and takes orders, and while taking an order it checks
  and lowers the stock on hand itself;
- `Warehouse.WarehouseService` receives goods, says where to pick them, and reports stock.

Both write to the same object. Split them into two **bounded contexts**.

## The target design

| Where | Type | What it is |
| --- | --- | --- |
| `Shop/Sales` | `Product` | a **record** `(string Sku, string Name, long PriceCents, bool Discontinued)` |
| | `Products` | an in-memory store: `void Save(Product)`, `Product? Find(string sku)` |
|  | `SalesService` | `SalesService(Products products, IStock stock)`: `Quote`, `Reprice`, `PlaceOrder` |
| `Shop/Warehouse/Api` | `IStock` | the published interface: `bool Reserve(string sku, int quantity)` |
| `Shop/Warehouse` | `StockItem` | a **record** `(string Sku, int WeightGrams, string Bin, int OnHand)` |
| | `StockItems` | an in-memory store, with the same two operations |
|  | `WarehouseService` | `WarehouseService(StockItems items)` implements `IStock`: `Receive`, `PickLocation`, `Stock` |
| `Shop/App.cs` | `App.Create(legacy)` | copies each legacy product into both stores and wires the contexts |

The relationship is **customer and supplier**: sales (downstream) uses only `Warehouse.Api`;
the warehouse knows nothing of sales. Neither context uses `Shop.Catalog` any more; it stays as
the legacy import format, read only by `App`. `ProductRepository` may stay, unused, or go.

The rules (`Order` and `Quote` keep their shape):

- `Quote(sku, quantity)` is price × quantity; `Reprice(sku, priceCents)` changes the sales
  price only.
- `PlaceOrder(orderId, sku, quantity)`: an unknown sku or a quantity below 1 throws an
  `ArgumentException`; a discontinued product throws
  `InvalidOperationException("not for sale: <sku>")`; then the stock is asked to reserve, and
  `false` throws `InvalidOperationException("out of stock: <sku>")`. The order total is price ×
  quantity.
- `Reserve(sku, quantity)` returns `false` (and changes nothing) for an unknown sku or when
  fewer are on hand, otherwise it lowers the count on hand. `Receive` raises it; the sku must
  be known and the quantity at least 1 (`ArgumentException`). `PickLocation` returns the bin,
  `Stock` the count on hand.

## What the grading tests check

- The graph: sales uses nothing in `Shop.Catalog` and nothing of the warehouse outside its
  `Api`; the warehouse uses nothing in `Shop.Sales` or `Shop.Catalog`.
- The two records hold exactly the components above.
- Every rule, through `App.Create` and through each context alone.
