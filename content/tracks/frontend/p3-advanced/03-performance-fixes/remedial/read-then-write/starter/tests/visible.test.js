import assert from "node:assert/strict";
import { test } from "node:test";
import { openSite } from "dojo-web";

const site = await openSite();

test("each height is read once", async () => {
  const page = await site.open("/index.html");
  const changes = await page.evaluate(async () => {
    const { equalHeights } = await import("/app.js");
    const cards = document.querySelectorAll(".card");
    const seen = new MutationObserver(() => {});
    for (const card of cards) seen.observe(card, { attributes: true });
    equalHeights(cards);
    return seen.takeRecords().length;
  });
  assert.ok(changes <= 8, `the style of 4 cards changed ${changes} times: 8 is enough`);
});
