import assert from "node:assert/strict";
import { test } from "node:test";
import { scan } from "./gradingGraph.ts";
import { createStore } from "../store/app.ts";

const newStore = () =>
  createStore([
    { sku: "pen", title: "Pen", priceCents: 150, weightGrams: 20, supplierCode: "S-1" },
    { sku: "lamp", title: "Desk lamp", priceCents: 3500, weightGrams: 1900, supplierCode: "S-2" },
    { sku: "desk", title: "Desk", priceCents: 25_000, weightGrams: 19_000, supplierCode: "S-3" },
  ]);

test("structure: the store keeps its boundaries", () => {
  const graph = scan("store");
  assert.ok(graph.has("store/orders/internal/orderService.ts"), "the scan found no store files");
  const bad: string[] = [];
  for (const [file, uses] of graph) {
    const [, here, part] = /^store\/(\w+)\/(\w+)\//.exec(file) ?? [];
    for (const used of uses) {
      const [, there, side] = /^store\/(\w+)\/(\w+)\//.exec(used) ?? [];
      if (here === undefined || there === undefined || side === "api") continue;
      if (here !== there || part === "api") bad.push(`${file} -> ${used}`);
    }
  }
  assert.deepEqual(bad, []);
});

test("the catalog publishes views", () => {
  const { catalog } = newStore();
  assert.deepEqual(catalog.product("lamp"), { sku: "lamp", name: "Desk lamp", priceCents: 3500, weightGrams: 1900 });
  assert.equal(catalog.product("nope"), undefined);
});

test("shipping works through its api alone", () => {
  const { shipping } = newStore();
  assert.deepEqual(shipping.ship("x", 2000), { orderId: "x", carrier: "letter", costCents: 450 });
  assert.deepEqual(shipping.ship("y", 2001), { orderId: "y", carrier: "parcel", costCents: 900 });
  assert.deepEqual(shipping.ship("z", 20_000), { orderId: "z", carrier: "parcel", costCents: 900 });
  assert.deepEqual(shipping.ship("w", 20_001), { orderId: "w", carrier: "freight", costCents: 4000 });
  assert.equal(shipping.shipments().length, 4);
});

test("orders add up goods and weight", () => {
  const store = newStore();
  const quantities = new Map([
    ["pen", 10],
    ["lamp", 1],
  ]);
  assert.deepEqual(store.orders.place("o-1", quantities), {
    orderId: "o-1",
    goodsCents: 5000,
    carrier: "parcel",
    shippingCents: 900,
  });
  assert.deepEqual(store.shipping.shipments(), [{ orderId: "o-1", carrier: "parcel", costCents: 900 }]);
});

test("a heavy order goes by freight", () => {
  assert.deepEqual(newStore().orders.place("o-2", new Map([["desk", 2]])), {
    orderId: "o-2",
    goodsCents: 50_000,
    carrier: "freight",
    shippingCents: 4000,
  });
});

test("bad orders ship nothing", () => {
  const store = newStore();
  const unknown = new Map([
    ["pen", 1],
    ["nope", 1],
  ]);
  assert.throws(() => store.orders.place("o-3", unknown), { name: "RangeError", message: "unknown sku nope" });
  assert.throws(() => store.orders.place("o-4", new Map([["pen", 0]])), RangeError);
  assert.deepEqual(store.shipping.shipments(), []);
});
