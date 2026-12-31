import assert from "node:assert/strict";
import { test } from "node:test";
import { openSite } from "dojo-web";

const site = await openSite({
  routes: { "GET /api/posts": () => ({ json: { posts: [{ id: 1, title: "Hello" }], nextPage: null } }) },
});

test("the first page is loaded at once", async () => {
  const page = await site.open("/index.html");
  await page.locator("#posts li").first().waitFor();
  assert.deepEqual(await page.locator("#posts li").allTextContents(), ["Hello"]);
  assert.equal(await page.locator("#status").textContent(), "1 post");
});
