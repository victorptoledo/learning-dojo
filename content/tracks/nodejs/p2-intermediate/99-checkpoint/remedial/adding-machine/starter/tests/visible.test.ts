import assert from "node:assert/strict";
import { Readable } from "node:stream";
import { test } from "node:test";
import { sumLines } from "../sum.ts";

test("adds up the lines", async () => {
  assert.deepEqual(await sumLines(Readable.from(["10\n20\n30\n"])), { count: 3, sum: 60 });
});
