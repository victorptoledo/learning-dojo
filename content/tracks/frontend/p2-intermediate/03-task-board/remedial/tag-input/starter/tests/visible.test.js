import assert from "node:assert/strict";
import { test } from "node:test";
import { openSite } from "dojo-web";

const site = await openSite();

test("Enter adds a tag", async () => {
  const page = await site.open("/index.html");
  await page.getByLabel("Add a tag").fill("Cat");
  await page.keyboard.press("Enter");
  assert.equal(await page.locator('#tags li[data-tag="cat"]').count(), 1);
});
