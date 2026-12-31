import assert from "node:assert/strict";
import { setTimeout as sleep } from "node:timers/promises";
import { test } from "node:test";
import { createAudit } from "../closing.ts";

test("two users overlap", async () => {
  const lines: string[] = [];
  const audit = createAudit((line) => lines.push(line));
  const work = (action: string, ms: number) => async () => {
    await sleep(ms);
    audit.log(action);
  };
  await Promise.all([audit.runAs("ana", work("paid", 20)), audit.runAs("ben", work("left", 5))]);
  assert.deepEqual(lines, ["ben: left", "ana: paid"]);
});
