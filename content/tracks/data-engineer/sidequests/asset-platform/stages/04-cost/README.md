Put numbers on the warehouse bill. `MIB`, `GIB`, `TIB` are 2^20, 2^30, 2^40 bytes.

| Name | Does |
| --- | --- |
| `billed_bytes(scanned)` | on-demand rules: rounded up to a whole MiB, at least 10 MiB, and 0 for 0 |
| `query_cost(scanned, price_per_tib)` | billed bytes in TiB × price |
| `cost_by_team(queries, price_per_tib)` | `{team: cost}` rounded to cents, most expensive team first (then by name) |
| `unused_tables(tables, queries, today, days=90)` | sorted names of the tables no query read in the last `days` days (a read on `today − days` is too old) |
| `storage_cost(tables, names, price_per_gib_month)` | monthly cost of storing those tables, rounded to cents |
| `pricing_choice(monthly_bytes, price_per_tib, slots, slot_hour_price, hours=730)` | `(choice, on_demand, capacity)`: on-demand cost of scanning that much, capacity cost of `slots` for the month, and `"on_demand"` when it is not dearer, `"capacity"` otherwise |

Queries are `{"team", "bytes"}` for costs and `{"table", "day"}` for reads; tables are
`{name: {"bytes": ...}}`.

> [!TIP]
> Cost per team is what turns a platform bill into decisions: the team that sees its own
> number is the one that adds the partition filter.
