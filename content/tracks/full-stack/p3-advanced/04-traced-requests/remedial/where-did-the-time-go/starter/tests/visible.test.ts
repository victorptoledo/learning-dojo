import assert from "node:assert/strict";
import { test } from "node:test";
import { measure, withTimings } from "../timing.ts";

test("one call to the database", async () => {
  let time = 0;
  const { result, header } = await withTimings(
    async () => measure("db", () => ((time += 52.44), "rows")),
    () => time,
  );
  assert.equal(result, "rows");
  assert.equal(header, "db;dur=52.4");
});
