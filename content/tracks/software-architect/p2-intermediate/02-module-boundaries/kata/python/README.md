# Module Boundaries (Python)

`store` is a modular monolith with three modules, each split in two:

```text
store.catalog.api         published: what other modules may use
store.catalog.internal    private: free to change
store.orders.api / .internal
store.shipping.api / .internal
store.app                 the composition root, outside every module
```

## Part 1: the rule

Write `violations(graph, root, modules)` in `fitness/module_rules.py`. `modules` are the names
of the modules (`"catalog"`, `"orders"`, `"shipping"`); a Python module belongs to one of them
when its name is `root.name` or starts with `root.name` and a dot. For every use `from -> to`
where **both** sides belong to a module:

- across two modules, the use is allowed only if `to` is in the other module's `api` (the
  module `api` itself or anything below it);
- inside one module, anything is allowed, except its `api` using its own `internal`: an api
  that exposes internal types publishes them too.

Uses from or to anything outside the modules (the composition root, the standard library) are
not checked. Return the violations as `"<from> -> <to>"`, sorted, without duplicates.

## Part 2: close the shortcuts

The architecture test lists them. The target:

| Type | What it does |
| --- | --- |
| `catalog.api.ProductView` | keeps its four fields and loses the `of(row)` factory |
| `catalog.internal.catalog_service.CatalogService` | maps its own rows to `ProductView` |
| `shipping.api.Shipping` | adds `ship(order_id, weight_grams) -> Shipment`; `shipments()` stays |
| `shipping.internal.shipping_service.ShippingService` | takes no arguments; ships by weight: up to 2000 g a `"letter"` for 450 cents, up to 20000 g a `"parcel"` for 900, above that `"freight"` for 4000 |
| `orders.internal.order_service.OrderService` | `OrderService(catalog, shipping)` provides `Orders` using only the two apis |
| `store.app.create(products)` | wires the modules through their apis |

`place(order_id, quantities)` (a mapping from sku to quantity) keeps its rules: every sku must
exist (`ValueError` with `"unknown sku <sku>"`) and every quantity be positive (`ValueError`),
checked before anything is shipped; the goods cost the sum of price × quantity; the parcel
weighs the sum of weight × quantity; the confirmation carries the carrier and the shipping
cost. The `OrderStore` in `orders.internal` is not needed any more: you may delete it or leave
it unused.

## What the grading tests check

- Your rule on small graphs: across modules, inside a module, what lies below an api, uses
  outside the modules, and modules whose names start alike.
- The store's own graph: the boundary rule holds.
- Orders, prices, weights, carriers and rejected orders, through `create`.
