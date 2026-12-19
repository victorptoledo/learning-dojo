import assert from "node:assert/strict";
import { describe, test } from "node:test";
import { dedupeSorted, mergeSorted } from "../crawler.ts";

/** An async source that records how far it was read and whether it was closed. */
function source<T>(items: T[], failAt?: number) {
  const log = { pulled: 0, closed: false };
  async function* gen() {
    try {
      for (const [i, item] of items.entries()) {
        if (i === failAt) throw new Error(`source failed at ${i}`);
        log.pulled++;
        yield item;
      }
    } finally {
      log.closed = true;
    }
  }
  return { iterable: gen(), log };
}

const byNumber = (a: number, b: number) => a - b;

async function all<T>(iterable: AsyncIterable<T>): Promise<T[]> {
  const out: T[] = [];
  for await (const item of iterable) out.push(item);
  return out;
}

describe("mergeSorted", () => {
  test("merges sorted sources into one sorted stream", async () => {
    const a = source([1, 4, 7, 10]);
    const b = source([2, 3, 11]);
    const c = source<number>([]);
    const d = source([5]);
    assert.deepEqual(await all(mergeSorted([a.iterable, b.iterable, c.iterable, d.iterable], byNumber)), [1, 2, 3, 4, 5, 7, 10, 11]);
    assert.ok(a.log.closed && b.log.closed && c.log.closed && d.log.closed);
  });

  test("ties come from the earlier source first", async () => {
    const a = source([{ k: 1, from: "a" }, { k: 2, from: "a" }]);
    const b = source([{ k: 1, from: "b" }, { k: 2, from: "b" }]);
    const merged = await all(mergeSorted([b.iterable, a.iterable], (x, y) => x.k - y.k));
    assert.deepEqual(merged.map((x) => `${x.k}${x.from}`), ["1b", "1a", "2b", "2a"]);
  });

  test("holds at most one item per source", async () => {
    const a = source([1, 2, 3, 4, 5, 6]);
    const b = source([10, 20, 30]);
    const run = mergeSorted([a.iterable, b.iterable], byNumber);
    await run.next(); // 1
    await run.next(); // 2
    assert.deepEqual([a.log.pulled, b.log.pulled], [2, 1], "the next item is pulled only when the consumer asks again");
    await run.return();
    assert.ok(a.log.closed && b.log.closed, "stopping early closes every source");
  });

  test("a failing source rejects the merge and closes the others", async () => {
    const a = source([1, 2, 3], 2);
    const b = source([5, 6, 7]);
    await assert.rejects(all(mergeSorted([a.iterable, b.iterable], byNumber)), /source failed at 2/);
    assert.ok(b.log.closed);
  });

  test("no sources is an empty stream", async () => {
    assert.deepEqual(await all(mergeSorted<number>([], byNumber)), []);
  });

  test("works with many sources", async () => {
    const sources = Array.from({ length: 50 }, (_, s) => source(Array.from({ length: 20 }, (_, i) => i * 50 + s)));
    const merged = await all(mergeSorted(sources.map((x) => x.iterable), byNumber));
    assert.deepEqual(merged, Array.from({ length: 1000 }, (_, i) => i));
  });
});

describe("dedupeSorted", () => {
  test("keeps the first of each run of equal keys", async () => {
    const people = source([
      { id: 1, v: "a" },
      { id: 1, v: "b" },
      { id: 2, v: "c" },
      { id: 3, v: "d" },
      { id: 3, v: "e" },
      { id: 1, v: "f" },
    ]);
    assert.deepEqual((await all(dedupeSorted(people.iterable, (p) => p.id))).map((p) => p.v), ["a", "c", "d", "f"]);
  });

  test("handles NaN and undefined keys as equal to themselves", async () => {
    const xs = source([Number.NaN, Number.NaN, 1]);
    assert.equal((await all(dedupeSorted(xs.iterable, (x) => x))).length, 2);
    const ys = source([undefined, undefined, 1]);
    assert.deepEqual(await all(dedupeSorted(ys.iterable, (y) => y)), [undefined, 1]);
  });

  test("merging two paged feeds and deduping gives one clean feed", async () => {
    const a = source([1, 3, 5, 7]);
    const b = source([3, 4, 5, 8]);
    assert.deepEqual(await all(dedupeSorted(mergeSorted([a.iterable, b.iterable], byNumber), (x) => x)), [1, 3, 4, 5, 7, 8]);
  });
});
