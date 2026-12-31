import assert from "node:assert/strict";
import { test } from "node:test";
import { openSite } from "dojo-web";

const site = await openSite();

test("the match is marked", async () => {
  const page = await site.open("/index.html");
  const html = await page.evaluate(async () => {
    const { highlight } = await import("/app.js");
    const out = document.querySelector("#out");
    out.replaceChildren(highlight("Reset your password", "your"));
    return out.innerHTML;
  });
  assert.equal(html, "Reset <mark>your</mark> password");
});
