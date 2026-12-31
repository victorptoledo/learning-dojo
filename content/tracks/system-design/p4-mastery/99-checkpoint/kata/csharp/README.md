# Cell Router (C#)

A service runs as **cells**: full, independent copies, each serving part of the tenants. You
write `CellRouter`, the data plane in front of them. It sends each tenant to a **shuffle
shard** of a few cells, so a poison tenant can only take down its own cells. It keeps working
with the last good map when the **control plane** is down or pushes a bad map. When cells fail,
it degrades on purpose instead of falling over.

`ICell`, `IControlPlane`, `CellMap`, `Request`, `Response`, `Priority`, `Outcome`, `Hashing`
and the two exceptions are given: do not change them.

```csharp
var router = new CellRouter(new CellMap(1, ["c1", "c2", "c3", "c4"], 2), controlPlane, cells);
router.ShardOf("acme");                                      // e.g. ["c3", "c1"]
router.Route(new Request("acme", Priority.Normal, "hello")); // Served by c3: "c3:hello"
```

## The map

A `CellMap(Version, Cells, ShardSize)` is **valid** when its version is at least 1, it lists at
least one cell, no cell twice and only cells the router knows (the keys of the `cells`
dictionary it was built with), and the shard size is between 1 and the number of cells.

- `CellRouter(initial, controlPlane, cells)`: an invalid initial map throws
  `ArgumentException`. The router starts from this map and **does not call the control plane**
  to start.
- `Map`: the map in use.
- `Refresh()` asks `controlPlane.Latest()` once and returns `true` only if it installed a new
  map:
  - `ControlPlaneDownException`: keep the map and return `false`. The data plane runs on the
    last good map (**static stability**).
  - A version **not higher** than the current one: ignore it (a replay or a lagging control
    plane replica), return `false`. Versions work like fencing tokens.
  - A newer but **invalid** map: keep the current one, count it in the property `RejectedMaps`
    and return `false`. A bad push must not take the data plane down.
  - Otherwise install it. Cells that left the map stop being ejected.

## Shuffle shards

`ShardOf(tenant)` is the `shardSize` cells of the map with the lowest score
`Hashing.Hash64($"{tenant}|{cell}")` (a `ulong`; ties by cell name), **lowest first**. That is
also the order in which they are tried. This is rendezvous hashing: when a cell joins, a
tenant's shard either stays the same or swaps one cell for the new one.

## Health

`Probe()` calls `Ping()` on every cell **of the map**. A cell is unhealthy when it answers
`false` or throws `CellDownException`.

- If **more than half** of the map's cells are unhealthy, the router stops trusting the checks:
  it ejects **no** cell and `Panicking` is `true`. A broken health checker, or a shared
  dependency, must not make the router send all traffic to a few cells.
- Otherwise it ejects exactly the unhealthy cells (replacing the previous ejections) and
  `Panicking` is `false`. `Ejected` lists them sorted by name.

## `Route(request)`

1. The **available** cells are the tenant's shard minus the ejected ones, in shard order.
2. **Shed** (return `new Response(Outcome.Shed)` without calling any cell):
   - while panicking, everything except `Priority.Critical`;
   - otherwise, `Priority.Batch` work when the shard is short of cells (some of its cells are
     ejected).
3. Try the available cells in order. The first one that answers gives
   `new Response(Outcome.Served, cell, body)`. A cell that throws `CellDownException` is
   skipped, and the router tries the next one.
4. If none answered: `new Response(Outcome.Unavailable)`.

A request is **never** sent to a cell outside its tenant's shard, even when the whole shard is
down. Spilling it over would spread a poison tenant to every cell. Routing and probing never
call the control plane.

## What the grading tests check

Map validation and refresh (down, stale, invalid, newer), shards against the rule above and how
few tenants move when a cell joins, failover inside the shard, the blast radius of a poison
tenant over 1,000 others, ejection, panic mode, shedding by priority, that the data plane never
needs the control plane, and that two routers in the same process share nothing.

> Tip: the state is the map, a set of ejected cells, the panic flag and a counter.
> `OrderBy(...).ThenBy(cell => cell, StringComparer.Ordinal).Take(...)` gives the shard.
