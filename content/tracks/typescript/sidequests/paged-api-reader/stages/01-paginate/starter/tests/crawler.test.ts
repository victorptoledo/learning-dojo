// Your own tests: `npm test` runs every tests/*.test.ts. Add more as you go.
import assert from "node:assert/strict";
import { test } from "node:test";
import { paginate } from "../crawler.ts";

test("paginate reads a single page", async () => {
  const items: number[] = [];
  for await (const item of paginate(async () => ({ items: [1, 2] }))) items.push(item);
  assert.deepEqual(items, [1, 2]);
});
