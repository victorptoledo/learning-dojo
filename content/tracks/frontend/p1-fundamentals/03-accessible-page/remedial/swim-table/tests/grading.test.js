import assert from "node:assert/strict";
import { test } from "node:test";
import { assertAccessible, assertValidHtml, openSite } from "dojo-web";

const site = await openSite();
const texts = (page, selector) =>
  page.locator(selector).evaluateAll((all) => all.map((one) => one.textContent.trim()));

test("three column headers", async () => {
  const page = await site.open();
  assert.deepEqual(await texts(page, "table > thead > tr > th[scope=col]"), ["Day", "Main pool", "Small pool"]);
});

test("every day is the header of its row", async () => {
  const page = await site.open();
  assert.deepEqual(await texts(page, "table > tbody > tr > th[scope=row]"), ["Monday", "Tuesday", "Wednesday", "Thursday"]);
  assert.equal(await page.getByRole("rowheader", { name: "Thursday" }).count(), 1);
});

test("the hours are in the right cells, and a dash is a word now", async () => {
  const page = await site.open();
  const rows = await page
    .locator("table > tbody > tr")
    .evaluateAll((all) => all.map((row) => [...row.querySelectorAll("td")].map((cell) => cell.textContent.trim())));
  assert.deepEqual(rows, [
    ["7 to 9", "Closed"],
    ["7 to 12", "9 to 11"],
    ["7 to 9 LSO", "9 to 11"],
    ["Closed", "9 to 11"],
  ]);
});

test("the abbreviation and the foreign sentence are marked", async () => {
  const page = await site.open();
  const abbr = page.locator(".notice abbr");
  assert.equal(await abbr.count(), 1, "no <abbr> in the notice");
  assert.equal(await abbr.textContent(), "LSO");
  assert.equal(await abbr.getAttribute("title"), "lane swimming only");
  assert.deepEqual(await texts(page, ".notice [lang=pt]"), ["A piscina fecha no feriado."]);
});

test("the old grid is gone and no ARIA role was needed", async () => {
  const page = await site.open();
  assert.equal(await page.locator("table").count(), 1, "no <table>");
  assert.equal(await page.locator("main div").count(), 0, "divs of the old grid are still there");
  assert.equal(await page.locator("[role]").count(), 0, "a role attribute is not needed");
});

test("valid HTML and no accessibility problems", async () => {
  const page = await site.open();
  assert.equal(await page.locator("table").count(), 1, "no <table>");
  await assertValidHtml("index.html");
  await assertAccessible(page);
});
