# Module Boundaries (TypeScript)

`store/` is a modular monolith with three modules, each split in two:

```text
store/catalog/api         published: what other modules may use
store/catalog/internal    private: free to change
store/orders/api, store/orders/internal
store/shipping/api, store/shipping/internal
store/app.ts              the composition root, outside every module
```

## Part 1: the rule

Write `violations(graph, root, modules)` in `fitness/moduleRules.ts`. `modules` are the names
of the modules (`"catalog"`, `"orders"`, `"shipping"`); a file belongs to a module when its
path starts with `root/name/`. For every use `from -> to` where **both** sides belong to a
module:

- across two modules, the use is allowed only if `to` is in the other module's `api` folder (or
  a subfolder of it);
- inside one module, anything is allowed, except a file of its `api` using a file of its
  `internal`: an api that exposes internal types publishes them too.

Uses from or to anything outside the modules (the composition root, the standard library) are
not checked. Return the violations as `"<from> -> <to>"`, sorted, without duplicates.

## Part 2: close the shortcuts

The architecture test lists them. The target:

| Type | What it does |
| --- | --- |
| `ProductView` in `catalog/api/catalog.ts` | keeps its four fields and loses the function `viewOf(row)` next to it |
| `CatalogService` in `catalog/internal` | maps its own rows to `ProductView` |
| `Shipping` in `shipping/api/shipping.ts` | adds `ship(orderId, weightGrams): Shipment`; `shipments()` stays |
| `ShippingService` in `shipping/internal` | takes no arguments; ships by weight: up to 2000 g a `"letter"` for 450 cents, up to 20000 g a `"parcel"` for 900, above that `"freight"` for 4000 |
| `OrderService` in `orders/internal` | `new OrderService(catalog, shipping)` provides `Orders` using only the two apis |
| `createStore(products)` | wires the modules through their apis |

`place(orderId, quantities)` (a `Map` from sku to quantity) keeps its rules: every sku must
exist (`RangeError` with `"unknown sku <sku>"`) and every quantity be positive (`RangeError`),
checked before anything is shipped; the goods cost the sum of price × quantity; the parcel
weighs the sum of weight × quantity; the confirmation carries the carrier and the shipping
cost. The `OrderStore` in `orders/internal` is not needed any more: you may delete it or leave
it unused.

## What the grading tests check

- Your rule on small graphs: across modules, inside a module, subfolders of an api, uses
  outside the modules, and modules whose names start alike.
- The store's own graph: the boundary rule holds.
- Orders, prices, weights, carriers and rejected orders, through `createStore`.
