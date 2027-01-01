import assert from "node:assert/strict";
import { test } from "node:test";
import { Kernel } from "../microkernel/kernel.ts";
import { Observable } from "../mvvm/observable.ts";

test("a plugin starts after the one it requires", () => {
  const order: string[] = [];
  const kernel = new Kernel();
  kernel.register({ id: "app", requires: ["db"], start: () => order.push("app") });
  kernel.register({ id: "db", requires: [], start: () => order.push("db") });
  kernel.start();
  assert.deepEqual(order, ["db", "app"]);
});

test("a subscriber sees the current value and changes", () => {
  const count = new Observable(1);
  const seen: number[] = [];
  count.subscribe((value) => seen.push(value));
  count.value = 2;
  assert.deepEqual(seen, [1, 2]);
});
