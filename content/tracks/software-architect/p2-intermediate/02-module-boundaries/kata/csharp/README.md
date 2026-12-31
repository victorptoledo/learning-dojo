# Module Boundaries (C#)

`Dojo.Store` is a modular monolith with three modules, each split in two:

```text
Dojo.Store.Catalog.Api         published: what other modules may use
Dojo.Store.Catalog.Internal    private: free to change
Dojo.Store.Orders.Api / .Internal
Dojo.Store.Shipping.Api / .Internal
Dojo.Store.App                 the composition root, outside every module
```

Inside one assembly the `internal` keyword does not help: every module could still use the
others' internal types. Splitting each module into its own project would; here a test does the
job.

## Part 1: the rule

Write `ModuleRules.Violations(graph, root, modules)` in `Fitness/ModuleRules.cs`. `modules` are
the names of the modules (`"Catalog"`, `"Orders"`, `"Shipping"`); a type belongs to a module
when its name starts with `root.Name` and a dot. For every use `from -> to` where **both**
sides belong to a module:

- across two modules, the use is allowed only if `to` is in the other module's `Api` namespace
  (or one nested in it);
- inside one module, anything is allowed, except a type of its `Api` using a type of its
  `Internal`: an api that exposes internal types publishes them too.

Uses from or to anything outside the modules (the composition root, the standard library) are
not checked. Return the violations as `"<from> -> <to>"`, sorted, without duplicates.

## Part 2: close the shortcuts

The architecture test lists them. The target:

| Type | What it does |
| --- | --- |
| `Catalog.Api.ProductView` | keeps its four fields and loses the `Of(row)` factory |
| `Catalog.Internal.CatalogService` | maps its own rows to `ProductView` |
| `Shipping.Api.IShipping` | adds `Shipment Ship(orderId, weightGrams)`; `Shipments()` stays |
| `Shipping.Internal.ShippingService` | takes no arguments; ships by weight: up to 2000 g a `"letter"` for 450 cents, up to 20000 g a `"parcel"` for 900, above that `"freight"` for 4000 |
| `Orders.Internal.OrderService` | `new OrderService(catalog, shipping)` provides `IOrders` using only the two apis |
| `App.Create(products)` | wires the modules through their apis |

`Place(orderId, quantities)` (a dictionary from sku to quantity) keeps its rules: every sku
must exist (`ArgumentException` with `"unknown sku <sku>"`) and every quantity be positive
(`ArgumentException`), checked before anything is shipped; the goods cost the sum of price ×
quantity; the parcel weighs the sum of weight × quantity; the confirmation carries the carrier
and the shipping cost. The `Orders.Internal.OrderStore` is not needed any more: you may delete
it or leave it unused.

## What the grading tests check

- Your rule on small graphs: across modules, inside a module, namespaces nested in an api, uses
  outside the modules, and modules whose names start alike.
- The store's own graph: the boundary rule holds.
- Orders, prices, weights, carriers and rejected orders, through `App.Create`.
