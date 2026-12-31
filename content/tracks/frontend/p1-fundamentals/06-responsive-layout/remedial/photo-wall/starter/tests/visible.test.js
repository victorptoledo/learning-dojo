import assert from "node:assert/strict";
import { test } from "node:test";
import { openSite } from "dojo-web";

const site = await openSite();

test("four columns at 832 pixels", async () => {
  const page = await site.open("/index.html", { width: 832 });
  const tops = await page.locator(".wall img:not(.wide)").evaluateAll((all) => all.map((one) => one.offsetTop));
  assert.equal(tops.filter((top) => top === tops[0]).length, 4);
});
