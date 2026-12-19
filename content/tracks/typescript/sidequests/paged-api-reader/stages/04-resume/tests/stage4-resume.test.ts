import assert from "node:assert/strict";
import { describe, test } from "node:test";
import { resumable, type Checkpoint } from "../crawler.ts";
import { drain, fakeApi, pagesOf } from "./fake-api.ts";

const pages = pagesOf(["a", "b", "c"], ["d"], [], ["e", "f"]);

describe("resumable", () => {
  test("yields each item with the checkpoint after it", async () => {
    const api = fakeApi(pages);
    const { items, result } = await drain(resumable(api.fetch));
    assert.deepEqual(items, [
      { item: "a", checkpoint: { cursor: undefined, done: 1, finished: false } },
      { item: "b", checkpoint: { cursor: undefined, done: 2, finished: false } },
      { item: "c", checkpoint: { cursor: "p2", done: 0, finished: false } },
      { item: "d", checkpoint: { cursor: "p3", done: 0, finished: false } },
      { item: "e", checkpoint: { cursor: "p4", done: 1, finished: false } },
      { item: "f", checkpoint: { cursor: undefined, done: 0, finished: true } },
    ]);
    assert.deepEqual(result, { pages: 4, items: 6 });
  });

  test("resuming from any checkpoint gives exactly the rest", async () => {
    const all = (await drain(resumable(fakeApi(pages).fetch))).items;
    for (const [i, { checkpoint }] of all.entries()) {
      const saved = JSON.parse(JSON.stringify(checkpoint)) as Checkpoint; // as a file would keep it
      const api = fakeApi(pages);
      const rest = (await drain(resumable(api.fetch, saved))).items.map((x) => x.item);
      assert.deepEqual(rest, all.slice(i + 1).map((x) => x.item), `after ${all[i]!.item}`);
    }
  });

  test("a stop in the middle of a page fetches that page again and skips what was done", async () => {
    const first = fakeApi(pages);
    let saved: Checkpoint | undefined;
    for await (const { item, checkpoint } of resumable(first.fetch)) {
      saved = checkpoint;
      if (item === "e") break;
    }
    assert.deepEqual(first.calls, ["first", "p2", "p3", "p4"]);
    const second = fakeApi(pages);
    const { items, result } = await drain(resumable(second.fetch, saved));
    assert.deepEqual(items.map((x) => x.item), ["f"]);
    assert.deepEqual(second.calls, ["p4"]);
    assert.deepEqual(result, { pages: 1, items: 1 });
  });

  test("a finished checkpoint fetches nothing", async () => {
    const api = fakeApi(pages);
    const { items, result } = await drain(resumable(api.fetch, { cursor: undefined, done: 0, finished: true }));
    assert.deepEqual([items, result, api.calls], [[], { pages: 0, items: 0 }, []]);
  });

  test("a checkpoint that no longer fits the page is an error", async () => {
    const api = fakeApi(pages);
    await assert.rejects(drain(resumable(api.fetch, { cursor: "p2", done: 3, finished: false })), /skips 3 items but the page has 1/);
    await assert.rejects(drain(resumable(api.fetch, { cursor: "p2", done: -1, finished: false })), RangeError);
  });

  test("an aborted signal stops before the next fetch", async () => {
    const controller = new AbortController();
    const api = fakeApi(pages);
    const seen: string[] = [];
    await assert.rejects(async () => {
      for await (const { item } of resumable(api.fetch, undefined, controller.signal)) {
        seen.push(item);
        if (item === "c") controller.abort(new Error("shutdown"));
      }
    }, /shutdown/);
    assert.deepEqual(seen, ["a", "b", "c"]);
    assert.deepEqual(api.calls, ["first"]);
  });
});
