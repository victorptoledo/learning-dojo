## The description

```text
# a small shop
module web abstract=0 total=8
module orders abstract=1 total=10
module core abstract=3 total=4
web -> orders
orders -> core
```

- `module NAME abstract=A total=T`: a module (lowercase letters, digits and `-`, starting
  with a letter) with `T` types, `A` of them abstract (interfaces and abstract classes).
- `FROM -> TO`: `FROM` depends on `TO` (spaces around `->` optional). The same dependency
  twice counts once. Dependencies may come before the modules they name.
- `#` starts a comment; blank lines are skipped.

`parse` throws `ArchitectureException` with every problem: first the line problems in line
order (`line N: module X is declared twice`, `line N: X needs 1 <= total and abstract <= total`,
`line N: X depends on itself`, `line N: cannot read 'TEXT'`), then the unknown modules of the
dependencies (`line N: unknown module X`, in line order, `FROM` before `TO`), then
`no modules` when there are none.

## `metrics()`

One `ModuleMetrics` per module, by name:

| Metric | Meaning |
|---|---|
| `afferent` (Ca) | how many modules depend on this one |
| `efferent` (Ce) | how many modules this one depends on |
| `instability` | `Ce / (Ca + Ce)`, and `0.0` for a module with neither |
| `abstractness` | `abstract / total` |
| `distance` | `|abstractness + instability - 1|`, how far the module is from the main sequence |

The three ratios are rounded to 3 decimals (`Math.round(x * 1000) / 1000.0`); the distance
is computed from the unrounded values.

> [!TIP]
> Keep the dependencies as a map from module to the set of modules it depends on: Ce is the
> size of a set, Ca is how many sets contain the module.
