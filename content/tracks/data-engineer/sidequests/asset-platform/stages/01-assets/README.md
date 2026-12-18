Describe assets and plan what to build.

| Name | Does |
| --- | --- |
| `Asset(name, deps=(), daily_from=None)` | given; `daily_from` (a `date`) makes it daily-partitioned |
| `asset.partitions(today)` | `["YYYY-MM-DD", ...]` from `daily_from` up to **yesterday** (a day is complete once it is over), empty if it starts today or later; `[None]` for an unpartitioned asset |
| `Platform(assets)` | checks and orders the assets: `.assets` (name → asset), `.order` |
| `platform.upstream_keys(name, partition, today)` | the `(asset, partition)` keys a key reads, in `deps` order |
| `platform.plan(state, today)` | the keys to materialize, in order |

**Checks** (`ValueError`): a duplicate name ("duplicate"), a dependency that does not exist
("unknown asset 'x'"), a cycle ("cycle between a, b": the assets left unordered, sorted), and a
daily asset that starts before a daily asset it reads ("starts before its upstream").

**Order:** every asset after its dependencies; when several are ready, the alphabetically first.

**Partition mapping:** a daily asset reading a daily one reads the same day; anything reading
an unpartitioned asset reads `(dep, None)`; an unpartitioned asset reading a daily one reads all
its partitions.

**Plan.** `state` maps a key to when it was last materialized (a number). Going through the
assets in order and each one's partitions in order, a key is planned when it is not in `state`,
or one of its upstream keys is planned, or was materialized after it.
