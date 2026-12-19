import assert from "node:assert/strict";
import { describe, test } from "node:test";
import { paginate } from "../crawler.ts";
import { drain, fakeApi, pagesOf } from "./fake-api.ts";

describe("paginate", () => {
  test("yields every item of every page and returns the stats", async () => {
    const api = fakeApi(pagesOf([1, 2], [], [3, 4, 5]));
    const { items, result } = await drain(paginate(api.fetch));
    assert.deepEqual(items, [1, 2, 3, 4, 5]);
    assert.deepEqual(result, { pages: 3, items: 5 });
    assert.deepEqual(api.calls, ["first", "p2", "p3"]);
  });

  test("fetches nothing until the first item is wanted", async () => {
    const api = fakeApi(pagesOf(["a"]));
    const run = paginate(api.fetch);
    assert.deepEqual(api.calls, []);
    assert.deepEqual(await run.next(), { done: false, value: "a" });
    assert.deepEqual(api.calls, ["first"]);
  });

  test("fetches a page only after the previous one is used up", async () => {
    const api = fakeApi(pagesOf([1, 2], [3, 4], [5]));
    const seen: number[] = [];
    for await (const item of paginate(api.fetch)) {
      seen.push(item);
      if (item === 3) break;
    }
    assert.deepEqual(seen, [1, 2, 3]);
    assert.deepEqual(api.calls, ["first", "p2"], "no page after the consumer stops");
  });

  test("starts from a cursor and stops after maxPages", async () => {
    const api = fakeApi(pagesOf([1], [2], [3], [4]));
    const { items, result } = await drain(paginate(api.fetch, { start: "p2", maxPages: 2 }));
    assert.deepEqual(items, [2, 3]);
    assert.deepEqual(result, { pages: 2, items: 2 });
  });

  test("an empty first page ends a run with no items", async () => {
    const api = fakeApi<number>({ first: { items: [] } });
    assert.deepEqual(await drain(paginate(api.fetch)), { items: [], result: { pages: 1, items: 0 } });
  });

  test("bad options throw at the call", () => {
    const api = fakeApi(pagesOf([1]));
    for (const maxPages of [0, -1, 1.5, Number.NaN]) {
      assert.throws(() => paginate(api.fetch, { maxPages }), RangeError);
    }
    assert.deepEqual(api.calls, []);
  });

  test("a cursor that comes back is an error, not an endless loop", async () => {
    const api = fakeApi({ first: { items: [1], next: "a" }, a: { items: [2], next: "b" }, b: { items: [3], next: "a" } });
    const seen: number[] = [];
    await assert.rejects(async () => {
      for await (const item of paginate(api.fetch)) seen.push(item);
    }, /cursor repeated: a/);
    assert.deepEqual(seen, [1, 2, 3]);
  });

  test("a failed fetch rejects the run after the items before it", async () => {
    const api = fakeApi({ first: { items: [1], next: "gone" } });
    const run = paginate(api.fetch);
    assert.deepEqual(await run.next(), { done: false, value: 1 });
    await assert.rejects(run.next(), /no page gone/);
    assert.deepEqual(await run.next(), { done: true, value: undefined });
  });
});
