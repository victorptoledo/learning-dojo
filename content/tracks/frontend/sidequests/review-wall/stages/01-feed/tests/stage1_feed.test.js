import assert from "node:assert/strict";
import { test } from "node:test";
import { openSite, assertAccessible, assertNoPageErrors, assertValidHtml } from "dojo-web";

const ROW = 120;
const many = Array.from({ length: 5000 }, (_, i) => ({
  id: i + 1,
  author: `Reviewer ${i + 1}`,
  rating: ((i + 1) * 7) % 5 + 1,
  body: `Review number ${i + 1}.`,
}));
const few = [
  { id: 1, author: "Marta", rating: 5, body: "Warm light, no flicker." },
  { id: 2, author: '<img src=x onerror="window.pwned=1">', rating: 4, body: "<b>Bold</b> claims & <script>window.pwned=2</script>" },
  { id: 3, author: "Joel", rating: 4, body: "Fine." },
];

const site = await openSite({ routes: { "GET /api/reviews": () => ({ json: many }) } });
const small = await openSite({ routes: { "GET /api/reviews": () => ({ json: few }) } });
const empty = await openSite({ routes: { "GET /api/reviews": () => ({ json: [] }) } });
const broken = await openSite({ routes: { "GET /api/reviews": () => ({ status: 500, json: { error: "boom" } }) } });
const slow = await openSite({ routes: { "GET /api/reviews": () => ({ json: few, delayMs: 600 }) } });

async function loaded(page) {
  await page.waitForFunction(() => document.querySelector("#reviews").getAttribute("aria-busy") === "false");
}
const articles = (page) =>
  page.$$eval("#reviews article", (all) =>
    all.map((a) => ({ pos: Number(a.getAttribute("aria-posinset")), size: Number(a.getAttribute("aria-setsize")), author: a.querySelector("h3")?.textContent.trim() })),
  );
async function scrollFeedTo(page, top) {
  await page.$eval("#reviews", (feed, y) => {
    feed.scrollTop = y;
  }, top);
}

test("the HTML is valid and the loaded page is accessible", async () => {
  await assertValidHtml("index.html");
  const page = await small.open("/index.html");
  await loaded(page);
  await assertAccessible(page);
});

test("the feed is busy until the reviews arrive", async () => {
  const page = await slow.open("/index.html");
  assert.equal(await page.locator("#reviews").getAttribute("aria-busy"), "true");
  await loaded(page);
  assert.equal(await page.locator("#reviews article").count(), 3);
});

test("the status sums the reviews up", async () => {
  const page = await small.open("/index.html");
  await loaded(page);
  assert.equal((await page.locator("#reviews-status").textContent()).trim(), "3 reviews, average 4.3 out of 5");
  const big = await site.open("/index.html");
  await loaded(big);
  assert.equal((await big.locator("#reviews-status").textContent()).trim(), "5000 reviews, average 3.0 out of 5");
});

test("each review is an article with its author, rating and text", async () => {
  const page = await small.open("/index.html");
  await loaded(page);
  assert.deepEqual(await articles(page), [
    { pos: 1, size: 3, author: "Marta" },
    { pos: 2, size: 3, author: '<img src=x onerror="window.pwned=1">' },
    { pos: 3, size: 3, author: "Joel" },
  ]);
  const first = page.locator("#reviews article").first();
  assert.match(await first.textContent(), /5 out of 5 stars/);
  assert.match(await first.textContent(), /Warm light, no flicker\./);
  assert.equal(await page.getByRole("article", { name: "Marta" }).count(), 1, "the article is named by its author");
});

test("text from the API stays text", async () => {
  const page = await small.open("/index.html");
  await loaded(page);
  assert.equal(await page.locator("#reviews img, #reviews b, #reviews script").count(), 0);
  assert.match(await page.locator("#reviews").textContent(), /<b>Bold<\/b> claims & <script>/);
  assert.equal(await page.evaluate(() => window.pwned), undefined);
  assertNoPageErrors(page);
});

test("5000 reviews put only a few rows in the DOM", async () => {
  const page = await site.open("/index.html");
  await loaded(page);
  const rows = await articles(page);
  assert.ok(rows.length >= 4 && rows.length <= 20, `between 4 and 20 articles, found ${rows.length}`);
  assert.deepEqual(rows[0], { pos: 1, size: 5000, author: "Reviewer 1" });
  assert.equal(await page.$eval("#reviews", (feed) => feed.scrollHeight), 5000 * ROW);
});

test("scrolling shows the rows at that position", async () => {
  const page = await site.open("/index.html");
  await loaded(page);
  await scrollFeedTo(page, 2500 * ROW);
  await page.waitForFunction(() => document.querySelector('#reviews article[aria-posinset="2501"]'));
  const offset = await page.$eval("#reviews", (feed) => {
    const row = feed.querySelector('article[aria-posinset="2501"]');
    return Math.round(row.getBoundingClientRect().top - feed.getBoundingClientRect().top - feed.clientTop);
  });
  assert.equal(offset, 0, "review 2501 is at the top of the feed");
  assert.equal(await page.locator('#reviews article[aria-posinset="2501"] h3').textContent(), "Reviewer 2501");
  const rows = await articles(page);
  assert.ok(rows.length <= 20, `still at most 20 articles, found ${rows.length}`);
  assert.equal(await page.locator('#reviews article[aria-posinset="1"]').count(), 0, "the first rows are gone");
});

test("the last review can be reached", async () => {
  const page = await site.open("/index.html");
  await loaded(page);
  await scrollFeedTo(page, 5000 * ROW);
  await page.waitForFunction(() => document.querySelector('#reviews article[aria-posinset="5000"]'));
  assert.equal(await page.locator('#reviews article[aria-posinset="5000"] h3').textContent(), "Reviewer 5000");
});

test("no reviews, or no answer, says so", async () => {
  const none = await empty.open("/index.html");
  await loaded(none);
  assert.equal((await none.locator("#reviews-status").textContent()).trim(), "No reviews yet.");
  const failed = await broken.open("/index.html");
  await loaded(failed);
  assert.equal((await failed.locator("#reviews-status").textContent()).trim(), "Reviews are unavailable right now.");
  assert.equal(await failed.locator("#reviews article").count(), 0);
  assertNoPageErrors(failed);
});
