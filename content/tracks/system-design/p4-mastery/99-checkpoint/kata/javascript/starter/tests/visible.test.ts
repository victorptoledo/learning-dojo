import assert from "node:assert/strict";
import { test } from "node:test";
import { CellRouter } from "../cellRouter.ts";
import { FakeCell, FakeControlPlane } from "./fakes.ts";

function setup() {
  const names = ["c1", "c2", "c3", "c4"];
  const cells = new Map(names.map((name) => [name, new FakeCell(name)]));
  return { cells, router: new CellRouter({ version: 1, cells: names, shardSize: 2 }, new FakeControlPlane(), cells) };
}

test("a tenant is served by the first cell of its shard", async () => {
  const { router } = setup();
  const [cell] = router.shardOf("acme");
  const response = await router.route({ tenant: "acme", priority: "normal", body: "hello" });
  assert.deepEqual(response, { outcome: "served", cell, body: `${cell}:hello` });
});

test("a poison request only takes down its own shard", async () => {
  const { cells, router } = setup();
  const response = await router.route({ tenant: "evil", priority: "normal", body: "poison" });
  assert.deepEqual(response, { outcome: "unavailable" });
  const down = [...cells].filter(([, cell]) => cell.down).map(([name]) => name);
  assert.deepEqual(down, router.shardOf("evil").sort());
});

test("the router keeps its map when the control plane is down", async () => {
  const { router } = setup();
  assert.equal(await router.refresh(), false);
  assert.equal(router.map().version, 1);
});
