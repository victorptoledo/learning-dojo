# Cell Router (TypeScript)

A service runs as **cells**: full, independent copies, each serving part of the tenants. You
write `CellRouter`, the data plane in front of them. It sends each tenant to a **shuffle
shard** of a few cells, so a poison tenant can only take down its own cells. It keeps working
with the last good map when the **control plane** is down or pushes a bad map. When cells fail,
it degrades on purpose instead of falling over.

`Cell`, `ControlPlane`, `CellMap`, `Request`, `Response`, `Priority`, `Outcome`, `hash64` and
the two error classes are given: do not change them.

```ts
const map = { version: 1, cells: ["c1", "c2", "c3", "c4"], shardSize: 2 };
const router = new CellRouter(map, controlPlane, cells);
router.shardOf("acme"); // e.g. ["c3", "c1"]
await router.route({ tenant: "acme", priority: "normal", body: "hello" }); // served by c3: "c3:hello"
```

## The map

A `CellMap` (`{ version, cells, shardSize }`) is **valid** when its version is at least 1, it
lists at least one cell, no cell twice and only cells the router knows (the keys of the `cells`
map it was built with), and the shard size is between 1 and the number of cells.

- `new CellRouter(initial, controlPlane, cells)`: an invalid initial map throws `RangeError`.
  The router starts from this map and **does not call the control plane** to start.
- `map()`: the map in use.
- `refresh()` asks `controlPlane.latest()` once and resolves to `true` only if it installed a
  new map:
  - `ControlPlaneDownError`: keep the map and return `false`. The data plane runs on the last
    good map (**static stability**).
  - A version **not higher** than the current one: ignore it (a replay or a lagging control
    plane replica), return `false`. Versions work like fencing tokens.
  - A newer but **invalid** map: keep the current one, count it in `rejectedMaps()` and return
    `false`. A bad push must not take the data plane down.
  - Otherwise install it. Cells that left the map stop being ejected.

## Shuffle shards

`shardOf(tenant)` is the `shardSize` cells of the map with the lowest score
``hash64(`${tenant}|${cell}`)`` (a `bigint`; ties by cell name), **lowest first**. That is also
the order in which they are tried. This is rendezvous hashing: when a cell joins, a tenant's
shard either stays the same or swaps one cell for the new one.

## Health

`probe()` calls `ping()` on every cell **of the map**. A cell is unhealthy when it answers
`false` or rejects with `CellDownError`. A cell is across the network, so its methods return
promises, and so does `probe`. Ping them all at the same time.

- If **more than half** of the map's cells are unhealthy, the router stops trusting the checks:
  it ejects **no** cell and `panicking()` is `true`. A broken health checker, or a shared
  dependency, must not make the router send all traffic to a few cells.
- Otherwise it ejects exactly the unhealthy cells (replacing the previous ejections) and
  `panicking()` is `false`. `ejected()` lists them sorted by name.

## `route(request)`

1. The **available** cells are the tenant's shard minus the ejected ones, in shard order.
2. **Shed** (resolve to `{ outcome: "shed" }` without calling any cell):
   - while panicking, everything except `"critical"`;
   - otherwise, `"batch"` work when the shard is short of cells (some of its cells are
     ejected).
3. Try the available cells in order. The first one that answers gives
   `{ outcome: "served", cell, body }`. A cell that rejects with `CellDownError` is skipped,
   and the router tries the next one.
4. If none answered: `{ outcome: "unavailable" }`.

A request is **never** sent to a cell outside its tenant's shard, even when the whole shard is
down. Spilling it over would spread a poison tenant to every cell. Routing and probing never
call the control plane.

## What the grading tests check

Map validation and refresh (down, stale, invalid, newer), shards against the rule above and how
few tenants move when a cell joins, failover inside the shard, the blast radius of a poison
tenant over 1,000 others, ejection, panic mode, shedding by priority, that the data plane never
needs the control plane, and that two routers in the same process share nothing.

> Tip: the state is the map, a set of ejected cells, the panic flag and a counter. You cannot
> subtract two `bigint`s in a comparator, because `sort` needs a number: compare them with `<`.
