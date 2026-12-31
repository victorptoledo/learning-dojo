import assert from "node:assert/strict";
import { test } from "node:test";
import { HOURS, isPriority } from "../priority.ts";
import { closeAll, countByPriority, isLate } from "../tickets.ts";

test("the hours of each priority", () => {
  assert.deepEqual({ ...HOURS }, { low: 72, normal: 24, urgent: 2 });
});

test("isPriority accepts only the list", () => {
  assert.equal(isPriority("normal"), true);
  for (const value of ["NORMAL", "", "toString", 1, null, undefined, ["low"]]) {
    assert.equal(isPriority(value), false, String(value));
  }
});

test("a ticket at its limit is not late", () => {
  assert.equal(isLate({ id: "t", priority: "normal", waitedHours: 24 }), false);
  assert.equal(isLate({ id: "t", priority: "normal", waitedHours: 24.5 }), true);
  assert.equal(isLate({ id: "t", priority: "low", waitedHours: 48 }), false);
});

test("every priority has a count", () => {
  assert.deepEqual(countByPriority([]), { low: 0, normal: 0, urgent: 0 });
  assert.deepEqual(
    countByPriority([
      { id: "a", priority: "low", waitedHours: 1 },
      { id: "b", priority: "urgent", waitedHours: 1 },
      { id: "c", priority: "low", waitedHours: 1 },
    ]),
    { low: 2, normal: 0, urgent: 1 },
  );
});

test("closeAll keeps going and keeps the order", async () => {
  const report = await closeAll(["a", "b", "c", "d"], async (id) => {
    if (id === "b") {
      throw new Error("locked");
    }
    if (id === "c") {
      return Promise.reject(404);
    }
  });
  assert.deepEqual(report, {
    closed: ["a", "d"],
    failed: [
      { id: "b", reason: "locked" },
      { id: "c", reason: "404" },
    ],
  });
});

test("closeAll runs at the same time", async () => {
  let running = 0;
  let most = 0;
  await closeAll(["a", "b", "c"], async () => {
    most = Math.max(most, ++running);
    await new Promise((resolve) => setTimeout(resolve, 5));
    running--;
  });
  assert.equal(most, 3);
});

test("closeAll survives a close that throws before its promise", async () => {
  const report = await closeAll(["a", "b"], (id) => {
    if (id === "a") {
      throw new Error("early");
    }
    return Promise.resolve();
  });
  assert.deepEqual(report, { closed: ["b"], failed: [{ id: "a", reason: "early" }] });
});
