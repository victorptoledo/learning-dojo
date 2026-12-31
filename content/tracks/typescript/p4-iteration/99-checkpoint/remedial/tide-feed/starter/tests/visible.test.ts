import assert from "node:assert/strict";
import { test } from "node:test";
import { records } from "../tides.ts";

test("splits one chunk into records", async () => {
  const chunks = [new TextEncoder().encode("Faro=1.8;Lagos=2.1;")];
  assert.deepEqual(await Array.fromAsync(records(chunks)), ["Faro=1.8", "Lagos=2.1"]);
});
