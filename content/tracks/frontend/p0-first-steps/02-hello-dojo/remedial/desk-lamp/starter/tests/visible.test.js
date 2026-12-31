import assert from "node:assert/strict";
import { test } from "node:test";
import { openSite } from "dojo-web";

const site = await openSite();

test("the page starts with the lamp off", async () => {
  const page = await site.open("/index.html");
  assert.equal(await page.locator("main#room > h1").textContent(), "Desk lamp");
  assert.equal(await page.locator("#state").textContent(), "The lamp is off.");
  assert.equal(await page.locator("button#switch").textContent(), "Turn on");
});
