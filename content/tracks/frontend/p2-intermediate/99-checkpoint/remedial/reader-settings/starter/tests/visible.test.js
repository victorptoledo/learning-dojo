import assert from "node:assert/strict";
import { test } from "node:test";
import { openSite } from "dojo-web";

const site = await openSite({
  routes: { "GET /api/settings": () => ({ json: { name: "Ada", digest: "daily", sounds: true } }) },
});

test("changes() keeps only what is different", async () => {
  const page = await site.open("/index.html");
  const out = await page.evaluate(async () => {
    const { changes } = await import("/app.js");
    return changes({ name: "Ada", sounds: true }, { name: "Ada", sounds: false });
  });
  assert.deepEqual(out, { sounds: false });
});
