Write `ApiDiff.diff(before, after)`: the changes between two lists of `Operation`s, matched by
`method + " " + path` (`Operation.key()`). Two operations with the same key in one list are an
`IllegalArgumentException`.

| Kind | Where | Breaking | Why |
| --- | --- | --- | --- |
| `operation-removed` / `operation-added` | `GET /orders` | yes / no | clients call it / nobody calls it yet |
| `param-added-required` | `GET /orders param region` | yes | old clients do not send it |
| `param-added` (optional) | | no | |
| `param-removed` | | no | the server ignores what it no longer reads |
| `param-type-changed` | | yes | old values may no longer parse |
| `param-now-required` / `param-now-optional` | | yes / no | |
| `field-removed` | `GET /orders field total` | yes | clients read it |
| `field-added` | | no | clients must ignore unknown fields |
| `field-type-changed` | | yes | |
| `field-now-optional` / `field-now-required` | | yes / no | a field that may now be missing breaks a client that expects it; one that is always there now breaks nobody |

Parameters (`params`) and response fields (`response`) are matched by name. A type change and a
required change on the same item are two changes. Return the changes sorted by `where`, then
`kind`.

> [!NOTE]
> The asymmetry is the whole point: be strict about what you require from clients and generous
> about what you give them, never the reverse, and old clients keep working.
