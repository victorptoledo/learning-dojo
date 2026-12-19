One request with `limit=100000`, a filter on an unindexed column and three nested expansions
can take the database down. Write `QueryGuard`, which checks a collection request before it
runs.

**`check(params, limits)`** reads the query parameters, in name order:

| Parameter | Rule | Problem |
| --- | --- | --- |
| `limit` | digits only, at least 1 (default `defaultPageSize`) | `limit: must be a positive integer` |
| | at most `maxPageSize`: refuse, do not clamp | `limit: at most 100` |
| `filter[<field>]` | only on `indexedFilters` | `filter[email]: not filterable (indexed fields: created, customer, status)`, sorted |
| `sort` | comma-separated fields, `-` for descending, each in `sortable` | `sort: cannot sort by name` |
| `expand` | comma-separated relations, each a key of `expandCost` | `expand: unknown relation invoices` |
| | at most `maxExpandDepth` levels (`lines.product` is 2) | `expand: lines.product.supplier is deeper than 2` |
| anything else | | `page: unknown parameter` |

- A `limit` longer than 9 digits counts as not a positive integer.
- An unknown relation gets only the unknown problem, not the depth problem.

**Results:**

- With problems, the result is `Checked(null, problems)`, in that order.
- Otherwise the **cost** is the page size × (1 + the sum of the expanded relations' costs).
  Over `maxCost`, the only problem is `cost 1600 is over the limit of 1000 (ask for fewer items
  or expand less)`.
- Otherwise the result is a `Query` with the page size, the filters sorted by field, the sort
  keys and relations as given, and the cost.

**`problem(problems)`** builds one `400` response, `Content-Type: application/problem+json`:
`{"type":"https://api.dojo.example/problems/invalid-query","title":"The query is not
allowed","status":400,"errors":[...]}`, on one line, with `\` and `"` escaped in each error.

> [!TIP]
> Refusing with a clear problem is kinder than a timeout: the client learns the limit at once,
> and the slow query never reaches the database.
