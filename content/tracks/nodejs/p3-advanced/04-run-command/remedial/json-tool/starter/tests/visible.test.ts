import assert from "node:assert/strict";
import { test } from "node:test";
import { askJson } from "../ask-json.ts";

test("parses what the program prints", async () => {
  const answer = await askJson(process.execPath, ["-e", 'console.log(JSON.stringify({ ok: true }))']);
  assert.deepEqual(answer, { ok: true });
});
