import assert from "node:assert/strict";
import { test } from "node:test";
import { openSite, assertAccessible, assertNoPageErrors, assertValidHtml } from "dojo-web";

const few = [5, 5, 4, 1].map((rating, i) => ({ id: i + 1, author: `Reviewer ${i + 1}`, rating, body: "Fine." }));
const many = Array.from({ length: 5000 }, (_, i) => ({ id: i + 1, author: `Reviewer ${i + 1}`, rating: (i % 5) + 1, body: "Fine." }));
const site = await openSite({ routes: { "GET /api/reviews": () => ({ json: few }) } });
const big = await openSite({ routes: { "GET /api/reviews": () => ({ json: many }) } });
const broken = await openSite({
  routes: { "GET /api/reviews": () => ({ json: few }), "GET /stats.js": () => ({ status: 500, body: "boom" }) },
});

async function loaded(page) {
  await page.waitForFunction(() => document.querySelector("#reviews").getAttribute("aria-busy") === "false");
}
const statsRequests = (s) => s.requests.filter((r) => r.path === "/stats.js").length;
const table = (page) =>
  page.$$eval("#stats tbody tr", (rows) => rows.map((tr) => [...tr.cells].map((c) => c.textContent.trim())));

test("the page is still valid, and accessible with the panel open", async () => {
  await assertValidHtml("index.html");
  const page = await site.open("/index.html");
  await loaded(page);
  await page.getByRole("button", { name: "Show statistics" }).click();
  await page.locator("#stats table").waitFor();
  await assertAccessible(page);
  assert.deepEqual(page.dojoConsole, []);
});

test("stats.js is not downloaded with the page", async () => {
  const before = statsRequests(site);
  const page = await site.open("/index.html");
  await loaded(page);
  await page.waitForTimeout(200);
  assert.equal(statsRequests(site), before);
  assert.equal(await page.locator("#stats").isHidden(), true);
  assert.equal(await page.getByRole("button", { name: "Show statistics" }).getAttribute("aria-expanded"), "false");
});

test("opening the panel loads stats.js once and shows the ratings", async () => {
  const before = statsRequests(site);
  const page = await site.open("/index.html");
  await loaded(page);
  const toggle = page.locator("#stats-toggle");
  await toggle.click();
  await page.locator("#stats table").waitFor();
  assert.equal(await toggle.getAttribute("aria-expanded"), "true");
  assert.equal((await toggle.textContent()).trim(), "Hide statistics");
  assert.equal((await page.locator("#stats caption").textContent()).trim(), "Ratings");
  assert.deepEqual(await table(page), [
    ["5 stars", "2", "50%"],
    ["4 stars", "1", "25%"],
    ["3 stars", "0", "0%"],
    ["2 stars", "0", "0%"],
    ["1 star", "1", "25%"],
  ]);
  await toggle.click();
  assert.equal(await page.locator("#stats").isHidden(), true);
  assert.equal(await toggle.getAttribute("aria-expanded"), "false");
  await toggle.click();
  await page.locator("#stats table").waitFor();
  assert.equal(statsRequests(site) - before, 1, "one download of stats.js");
});

test("the table headers have scopes", async () => {
  const page = await site.open("/index.html");
  await loaded(page);
  await page.locator("#stats-toggle").click();
  await page.locator("#stats table").waitFor();
  assert.deepEqual(await page.$$eval("#stats thead th", (all) => all.map((th) => th.scope)), ["col", "col", "col"]);
  assert.deepEqual(await page.$$eval("#stats tbody th", (all) => all.map((th) => th.scope)), ["row", "row", "row", "row", "row"]);
});

test("5000 reviews split evenly", async () => {
  const page = await big.open("/index.html");
  await loaded(page);
  await page.locator("#stats-toggle").click();
  await page.locator("#stats table").waitFor();
  assert.deepEqual((await table(page)).map((row) => row.slice(1)), Array(5).fill(["1000", "20%"]));
});

test("a failed download says so", async () => {
  const page = await broken.open("/index.html");
  await loaded(page);
  await page.locator("#stats-toggle").click();
  await page.waitForFunction(() => document.querySelector("#stats").textContent.trim());
  assert.equal((await page.locator("#stats").textContent()).trim(), "Statistics could not load.");
  assertNoPageErrors(page);
});
