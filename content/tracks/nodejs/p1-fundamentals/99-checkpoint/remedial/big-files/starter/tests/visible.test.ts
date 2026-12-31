import assert from "node:assert/strict";
import { mkdtemp, writeFile } from "node:fs/promises";
import { tmpdir } from "node:os";
import path from "node:path";
import { test } from "node:test";
import { largest } from "../big.ts";

test("the largest file comes first", async () => {
  const root = await mkdtemp(path.join(tmpdir(), "big-"));
  await writeFile(path.join(root, "small.txt"), "ab");
  await writeFile(path.join(root, "large.txt"), "abcdef");
  assert.deepEqual(await largest(root, 1), [{ file: "large.txt", size: 6 }]);
});
