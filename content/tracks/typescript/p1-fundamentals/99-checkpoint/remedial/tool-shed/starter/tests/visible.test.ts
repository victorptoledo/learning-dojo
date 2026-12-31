import assert from "node:assert/strict";
import { test } from "node:test";
import { parseTool } from "../shed.ts";

test("parses a line", () => {
  assert.deepEqual(parseTool("h1, Hammer, 2"), {
    ok: true,
    value: { id: "h1", name: "Hammer", copies: 2 },
  });
});
