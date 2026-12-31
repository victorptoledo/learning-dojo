import assert from "node:assert/strict";
import { test } from "node:test";
import { openSite } from "dojo-web";

const site = await openSite();

test("relative() in English", async () => {
  const page = await site.open("/index.html");
  const out = await page.evaluate(async () => {
    const { relative } = await import("/time-ago.js");
    return [relative(-5 * 60_000, "en"), relative(2 * 3_600_000, "en")];
  });
  assert.deepEqual(out, ["5 minutes ago", "in 2 hours"]);
});
