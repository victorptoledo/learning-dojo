import assert from "node:assert/strict";
import { test } from "node:test";
import { CellRouter } from "../cellRouter.ts";
import type { CellMap, Priority, Response } from "../cells.ts";
import { hash64 } from "../hashing.ts";
import { FakeCell, FakeControlPlane } from "./fakes.ts";

const cellMap = (version: number, cells: string[], shardSize: number): CellMap => ({ version, cells, shardSize });

/** A router over the cells c1, c2, ... and the fakes behind it. */
function setup(count: number, shardSize: number, spare = 0) {
  const names = Array.from({ length: count + spare }, (_, i) => `c${i + 1}`);
  const fakes = new Map(names.map((name) => [name, new FakeCell(name)]));
  const control = new FakeControlPlane();
  const router = new CellRouter(cellMap(1, names.slice(0, count), shardSize), control, fakes);
  const cell = (name: string): FakeCell => fakes.get(name)!;
  const send = (tenant: string, priority: Priority = "normal", body = "x"): Promise<Response> =>
    router.route({ tenant, priority, body });
  const outcome = async (tenant: string, priority: Priority) => (await send(tenant, priority)).outcome;
  const shard = (tenant: string) => router.shardOf(tenant) as [string, string];
  return { names, fakes, control, router, cell, send, outcome, shard };
}

test("the initial map must be valid", () => {
  const { names, control, fakes } = setup(4, 2);
  for (const bad of [
    cellMap(0, names, 2),
    cellMap(1, [], 1),
    cellMap(1, ["c1", "c1"], 1),
    cellMap(1, ["c1", "c9"], 1),
    cellMap(1, names, 0),
    cellMap(1, names, 5),
  ]) {
    assert.throws(() => new CellRouter(bad, control, fakes), RangeError);
  }
  assert.equal(new CellRouter(cellMap(3, names, 4), control, fakes).map().version, 3);
  assert.equal(control.calls, 0, "a router starts without the control plane");
});

test("a shard is the cells with the lowest score for the tenant", () => {
  const { names, router } = setup(8, 3);
  for (let i = 0; i < 200; i++) {
    const scores = new Map(names.map((name) => [hash64(`tenant-${i}|${name}`), name]));
    const lowest = [...scores.keys()].sort((a, b) => (a < b ? -1 : 1)).slice(0, 3);
    assert.deepEqual(router.shardOf(`tenant-${i}`), lowest.map((score) => scores.get(score)));
  }
});

test("a new cell only takes tenants onto itself", async () => {
  const { names, control, router } = setup(8, 2, 1);
  const before = Array.from({ length: 500 }, (_, i) => router.shardOf(`t${i}`));
  control.next = cellMap(2, names, 2);
  assert.equal(await router.refresh(), true);
  const added = before.flatMap((old, i) => router.shardOf(`t${i}`).filter((cell) => !old.includes(cell)));
  assert.ok(added.every((cell) => cell === "c9"), "a tenant may only gain c9");
  assert.ok(added.length > 50 && added.length < 180, `about 2 in 9 tenants get the new cell, got ${added.length}`);
});

test("only a newer valid map replaces the one in use", async () => {
  const { control, router } = setup(4, 2);
  const original = router.map();
  for (const stale of [original, cellMap(0, ["c1"], 1)]) {
    control.next = stale;
    assert.equal(await router.refresh(), false);
  }
  assert.equal(router.rejectedMaps(), 0, "old maps are ignored, not counted as rejected");
  for (const bad of [
    cellMap(5, ["c1", "c7"], 1),
    cellMap(6, ["c1", "c2"], 3),
    cellMap(7, [], 1),
    cellMap(8, ["c2", "c2", "c3"], 1),
  ]) {
    control.next = bad;
    assert.equal(await router.refresh(), false, `version ${bad.version}`);
  }
  assert.equal(router.rejectedMaps(), 4);
  assert.deepEqual(router.map(), original, "a bad push must not take the data plane down");
  control.next = cellMap(9, ["c1", "c2", "c3"], 2);
  assert.equal(await router.refresh(), true);
  assert.equal(router.map().version, 9);
});

test("the data plane does not need the control plane", async () => {
  const { control, router, outcome } = setup(6, 2);
  assert.equal(await router.refresh(), false);
  for (let i = 0; i < 100; i++) assert.equal(await outcome(`t${i}`, "normal"), "served");
  await router.probe();
  assert.equal(control.calls, 1, "routing and probing never call the control plane");
});

test("a failing cell is skipped within the shard", async () => {
  const { fakes, cell, send, shard } = setup(8, 2);
  const [first, second] = shard("acme");
  cell(first).down = true;
  assert.deepEqual(await send("acme"), { outcome: "served", cell: second, body: `${second}:x` });
  cell(second).down = true;
  assert.deepEqual(await send("acme"), { outcome: "unavailable" });
  const called = [...fakes].filter(([, fake]) => fake.handled.length > 0).map(([name]) => name);
  assert.deepEqual(called, [first, second].sort(), "a request never leaves its tenant's shard");
});

test("a poison tenant only hurts tenants with exactly its shard", async () => {
  const { router, send, shard } = setup(8, 2);
  const evil = shard("evil").sort();
  assert.equal((await send("evil", "critical", "poison")).outcome, "unavailable");
  await router.probe();
  assert.deepEqual(router.ejected(), evil);
  let unavailable = 0;
  for (let i = 0; i < 1000; i++) {
    const response = await send(`t${i}`);
    if (shard(`t${i}`).sort().join() === evil.join()) {
      assert.equal(response.outcome, "unavailable");
      unavailable++;
    } else {
      assert.ok(response.outcome === "served" && !evil.includes(response.cell), `t${i}`);
    }
  }
  assert.ok(unavailable > 10 && unavailable < 80, `about 1 in 28 tenants share the whole shard, got ${unavailable}`);
});

test("ejected cells are not called at all", async () => {
  const { router, cell, outcome, shard } = setup(8, 2);
  const mine = shard("acme").map(cell);
  for (const fake of mine) fake.failsPing = true;
  await router.probe();
  assert.equal(await outcome("acme", "critical"), "unavailable");
  assert.deepEqual(mine.map((fake) => fake.handled.length), [0, 0]);
  for (const fake of mine) fake.failsPing = false;
  await router.probe();
  assert.deepEqual(router.ejected(), [], "a cell that is healthy again comes back");
  assert.equal(await outcome("acme", "normal"), "served");
});

test("a shard short of cells sheds batch work only", async () => {
  const { router, cell, send, outcome, shard } = setup(8, 2);
  const [first, second] = shard("acme");
  cell(first).failsPing = true;
  await router.probe();
  assert.deepEqual(await send("acme", "batch"), { outcome: "shed" });
  assert.equal(cell(second).handled.length, 0, "shed work costs the cells nothing");
  assert.equal(await outcome("acme", "normal"), "served");
  assert.equal(await outcome("acme", "critical"), "served");
  assert.equal(cell(second).handled.length, 2);
  const untouched = Array.from({ length: 100 }, (_, i) => `t${i}`).find((tenant) => !shard(tenant).includes(first));
  assert.equal(await outcome(untouched!, "batch"), "served", "a full shard keeps its batch work");
});

test("when most cells look sick the router trusts none of the checks", async () => {
  const { router, cell, outcome } = setup(8, 2);
  for (const name of ["c1", "c2", "c3", "c4", "c5"]) cell(name).failsPing = true; // they still serve
  await router.probe();
  assert.equal(router.panicking(), true);
  assert.deepEqual(router.ejected(), [], "ejecting 5 of 8 cells would overload the other 3");
  assert.equal(await outcome("acme", "critical"), "served");
  assert.equal(await outcome("acme", "normal"), "shed");
  assert.equal(await outcome("acme", "batch"), "shed");
  cell("c5").failsPing = false;
  await router.probe();
  assert.equal(router.panicking(), false, "exactly half is still trusted");
  assert.deepEqual(router.ejected(), ["c1", "c2", "c3", "c4"]);
});

test("a cell removed from the map is no longer ejected or probed", async () => {
  const { control, router, cell } = setup(4, 1);
  cell("c3").failsPing = true;
  await router.probe();
  assert.deepEqual(router.ejected(), ["c3"]);
  control.next = cellMap(2, ["c1", "c2", "c4"], 1);
  assert.equal(await router.refresh(), true);
  assert.deepEqual(router.ejected(), []);
  await router.probe();
  assert.equal(cell("c3").pings, 1, "only the cells of the map are checked");
  for (let i = 0; i < 50; i++) assert.ok(!router.shardOf(`t${i}`).includes("c3"));
});

test("two routers share nothing", async () => {
  const first = setup(4, 1);
  const second = setup(4, 1);
  first.cell("c1").failsPing = true;
  await first.router.probe();
  first.control.next = cellMap(2, [], 1);
  await first.router.refresh();
  assert.deepEqual([first.router.ejected(), first.router.rejectedMaps()], [["c1"], 1]);
  assert.deepEqual([second.router.ejected(), second.router.rejectedMaps()], [[], 0]);
});
