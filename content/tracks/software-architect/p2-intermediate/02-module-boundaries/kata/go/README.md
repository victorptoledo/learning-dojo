# Module Boundaries (Go)

`dojo/store` is a modular monolith with three modules, each split in two:

```text
dojo/store/catalog            published: the module's own package is its api
dojo/store/catalog/...        private: every package below it is free to change
dojo/store/orders, dojo/store/shipping    the same
dojo/store                    the composition root, outside every module
```

Go has a rule of its own for this: a package below a folder called `internal` can only be
imported from the folder that holds it. It is too strict for this layout, because the
composition root in `dojo/store` has to import every module's private packages to wire them. So
here a test guards the boundary.

## Part 1: the rule

Write `fitness.ModuleViolations(graph, root, modules)` in `fitness/module_rules.go`. `modules`
are the names of the modules (`"catalog"`, `"orders"`, `"shipping"`); a package belongs to a
module when its path is `root/name` or starts with `root/name/`. For every use `from -> to`
where **both** sides belong to a module:

- across two modules, the use is allowed only if `to` is the other module's own package,
  `root/name`;
- inside one module, anything is allowed, except the module's own package using a package below
  it: an api that exposes internal types publishes them too.

Uses from or to anything outside the modules (the composition root, the standard library) are
not checked. Return the violations as `"<from> -> <to>"`, sorted, without duplicates.

## Part 2: close the shortcuts

The architecture test lists them. The target:

| Type | What it does |
| --- | --- |
| `catalog.ProductView` | keeps its four fields and loses the function `ProductViewOf(row)` next to it |
| `lookup.Service` (`catalog/lookup`) | maps its own rows to `ProductView` |
| `shipping.Shipping` | adds `Ship(orderID, weightGrams) Shipment`; `Shipments()` stays |
| `carriers.Service` (`shipping/carriers`) | takes no arguments: its zero value works; ships by weight: up to 2000 g a `"letter"` for 450 cents, up to 20000 g a `"parcel"` for 900, above that `"freight"` for 4000 |
| `placing.Service` (`orders/placing`) | `placing.NewService(catalog, shipping)` provides `orders.Orders` using only the two apis |
| `store.New(products)` | wires the modules through their apis |

`Place(orderID, quantities)` (a map from sku to quantity) keeps its rules: every sku must exist
(an error with `"unknown sku <sku>"`) and every quantity be positive (an error), checked before
anything is shipped; the goods cost the sum of price × quantity; the parcel weighs the sum of
weight × quantity; the confirmation carries the carrier and the shipping cost. The package
`orders/weights` is not needed any more: you may delete it or leave it unused.

## What the grading tests check

- Your rule on small graphs: across modules, inside a module, nested private packages, uses
  outside the modules, and modules whose names start alike.
- The store's own graph: the boundary rule holds.
- Orders, prices, weights, carriers and rejected orders, through `store.New`.
