import assert from "node:assert/strict";
import { test } from "node:test";
import { readFile } from "node:fs/promises";
import { openSite, assertAccessible, assertNoPageErrors, assertValidHtml } from "dojo-web";

const THANKS = "<!doctype html><html lang=en><title>Thanks</title><p>Thanks!</p></html>";
const index = await readFile("index.html", "utf8");
// The same page with "3 stars" already selected in the fallback, as a server would render it.
const preset = index.replace('<option value="3">', '<option value="3" selected>');
const site = await openSite({
  routes: {
    "POST /api/feedback": () => ({ body: THANKS, headers: { "content-type": "text/html" } }),
    "GET /preset.html": () => ({ body: preset, headers: { "content-type": "text/html; charset=utf-8" } }),
  },
});

async function ready(page) {
  await page.waitForFunction(() => customElements.get("star-rating") && document.querySelector("star-rating").shadowRoot);
  return page.getByRole("radiogroup", { name: "Overall rating" });
}
const posted = () => site.requests.filter((r) => r.method === "POST" && r.path === "/api/feedback");
const lastForm = () => new URLSearchParams(posted().at(-1).body);

test("the page is still valid and accessible", async () => {
  await assertValidHtml("index.html");
  const page = await site.open("/index.html");
  await ready(page);
  await assertAccessible(page);
});

test("the fallback is a labelled select inside <star-rating>", async () => {
  assert.ok(preset !== index, 'index.html has <option value="3"> in the fallback');
  const page = await site.open("/index.html", { javaScriptEnabled: false });
  const select = page.locator("star-rating select");
  assert.equal(await select.count(), 1);
  assert.equal(await select.getAttribute("name"), "score");
  assert.equal(await page.getByLabel("Overall rating").evaluate((el) => el.localName), "select");
  assert.deepEqual(await select.locator("option").evaluateAll((all) => all.map((o) => o.value)), ["", "1", "2", "3", "4", "5"]);
});

test("without JavaScript the form still works", async () => {
  const page = await site.open("/index.html", { javaScriptEnabled: false });
  await page.getByLabel("Your name").fill("Ana");
  await page.getByLabel("Overall rating").selectOption("4");
  await Promise.all([page.waitForURL("**/api/feedback"), page.getByRole("button", { name: "Send feedback" }).click()]);
  assert.deepEqual(lastForm().getAll("score"), ["4"]);
});

test("without JavaScript the fallback is required too", async () => {
  const page = await site.open("/index.html", { javaScriptEnabled: false });
  assert.equal(await page.evaluate(() => document.forms.feedback.checkValidity()), false);
});

test("once upgraded, the select is hidden and disabled, and the score is sent once", async () => {
  const page = await site.open("/index.html");
  const group = await ready(page);
  assert.equal(await page.locator("star-rating select").isVisible(), false);
  assert.equal(await page.locator("star-rating select").isDisabled(), true);
  await group.getByRole("radio", { name: "5 stars" }).click();
  await Promise.all([page.waitForURL("**/api/feedback"), page.getByRole("button", { name: "Send feedback" }).click()]);
  assert.deepEqual(lastForm().getAll("score"), ["5"]);
});

test("a value chosen in the fallback becomes the starting value", async () => {
  const page = await site.open("/preset.html");
  const group = await ready(page);
  assert.equal(await group.getByRole("radio", { name: "3 stars" }).getAttribute("aria-checked"), "true");
  await group.getByRole("radio", { name: "1 star" }).click();
  await page.getByRole("button", { name: "Start over" }).click();
  assert.equal(await page.$eval("star-rating", (el) => el.value), 3, "reset goes back to 3");
  assertNoPageErrors(page);
});
