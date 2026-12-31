import assert from "node:assert/strict";
import { test } from "node:test";
import { setImmediate as tick } from "node:timers/promises";
import { measure, withTimings } from "../timing.ts";

let time = 0;
const now = () => time;

async function slow<T>(ms: number, value: T): Promise<T> {
  await tick();
  time += ms;
  return value;
}

test("values and promises, in the order of their start", async () => {
  const { result, header } = await withTimings(async () => {
    const rows = await measure("db", () => slow(5, ["a"]));
    const text = measure("render", () => ((time += 8), rows.join()));
    return measure("db", () => slow(47.44, text));
  }, now);
  assert.equal(result, "a");
  assert.equal(header, 'db;dur=52.4;desc="2 calls", render;dur=8');
});

test("the name that starts first is first, also when it ends last", async () => {
  const { header } = await withTimings(async () => {
    await measure("outer", async () => {
      await measure("inner", () => slow(3, 0));
      await slow(4, 0);
    });
  }, now);
  assert.equal(header, "outer;dur=7, inner;dur=3");
});

test("a value stays a value", async () => {
  await withTimings(async () => {
    assert.equal(measure("x", () => 7), 7);
    assert.ok(measure("y", async () => 7) instanceof Promise);
  });
  assert.equal(measure("outside", () => 7), 7);
});

test("two requests at the same time do not mix", async () => {
  const request = (name: string, calls: number) =>
    withTimings(async () => {
      for (let i = 0; i < calls; i++) {
        await tick();
        await measure(name, () => tick());
      }
    }, () => 0);
  const [a, b] = await Promise.all([request("a", 3), request("b", 1)]);
  assert.equal(a.header, 'a;dur=0;desc="3 calls"');
  assert.equal(b.header, "b;dur=0");
});

test("errors count and go on", async () => {
  const { header } = await withTimings(async () => {
    assert.throws(() => measure("sync", () => {
      time += 2;
      throw new TypeError("no");
    }), TypeError);
    await assert.rejects(measure("async", async () => {
      await slow(3, 0);
      throw new TypeError("no");
    }), TypeError);
  }, now);
  assert.equal(header, "sync;dur=2, async;dur=3");
  await assert.rejects(withTimings(async () => Promise.reject(new TypeError("no"))), TypeError);
});

test("nothing measured, or not finished", async () => {
  assert.deepEqual(await withTimings(async () => 1), { result: 1, header: "" });
  const { promise, resolve } = Promise.withResolvers<void>();
  const { header } = await withTimings(async () => void measure("late", () => promise));
  assert.equal(header, "");
  resolve();
});

test("bad names", () => {
  let ran = false;
  for (const name of ["", "two words", "a;b", 'a"', "ü"]) {
    assert.throws(() => measure(name, () => (ran = true)), RangeError);
  }
  assert.equal(ran, false);
});
