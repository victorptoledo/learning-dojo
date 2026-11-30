The description may now declare layers, **top first**, and the line `layers strict`:

```text
layer web: web
layer app: orders billing
layer domain: core
layers strict
```

New `parse` problems, added after the stage 1 ones, in line order: `line N: unknown module X`,
`line N: layer X is declared twice`, `line N: X is already in layer Y`.

## `layerViolations()`

Empty when no layer is declared. Otherwise, for each dependency in the order of the
description between two layered modules:

- `core (domain) depends on orders (app): a lower layer depends on a higher one` when the
  target is in a higher layer;
- with `layers strict` only, `web (web) skips app to depend on core (domain)` when the target
  is more than one layer below (the message names the first layer skipped).

Dependencies inside one layer are fine. Then, by name, each module in no layer:
`billing is in no layer`. Add `layers()` too: the layer names, top first.

> [!TIP]
> Give each layered module the index of its layer: every rule is then a comparison of two
> numbers.
