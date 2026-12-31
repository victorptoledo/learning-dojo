import assert from "node:assert/strict";
import { test } from "node:test";
import { openSite } from "dojo-web";

const site = await openSite();

test("a click brings the player", async () => {
  const page = await site.open("/index.html");
  assert.equal(await page.locator("iframe").count(), 0, "no player before the click");
  await page.locator(".play").first().click();
  assert.equal(await page.locator(".video iframe").count(), 1);
});
