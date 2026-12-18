import assert from "node:assert/strict";
import { test } from "node:test";
import { openSite, assertAccessible, assertNoPageErrors, assertValidHtml } from "dojo-web";

const many = Array.from({ length: 4998 }, (_, i) => ({
  id: i + 1,
  author: `Reviewer ${i + 1}`,
  rating: (i % 5) + 1,
  body: `Review number ${i + 1}.`,
}));
many.push(
  { id: 4999, author: "José Álvarez", rating: 5, body: "", bodyHtml: "<p>Très <em>bien</em>, a lovely lamp</p>" },
  { id: 5000, author: "Kim", rating: 4, body: "", bodyHtml: "<p>Crème brûlée colour</p><script>nothing</script>" },
);
const site = await openSite({ routes: { "GET /api/reviews": () => ({ json: many }) } });

async function loaded(page) {
  await page.waitForFunction(() => document.querySelector("#reviews").getAttribute("aria-busy") === "false");
}
const status = async (page) => (await page.locator("#reviews-status").textContent()).trim();
async function searchFor(page, text) {
  const before = await status(page);
  await page.getByLabel("Search reviews").fill(text);
  await page.waitForFunction((old) => document.querySelector("#reviews-status").textContent.trim() !== old, before);
}
const authors = (page) => page.$$eval("#reviews article h3", (all) => all.map((h) => h.textContent.trim()));

test("the page is still valid and accessible", async () => {
  await assertValidHtml("index.html");
  const page = await site.open("/index.html");
  await loaded(page);
  await assertAccessible(page);
  assert.equal(await page.getByLabel("Search reviews").getAttribute("type"), "search");
});

test("search waits until typing pauses for 200 ms", async () => {
  const page = await site.open("/index.html");
  await loaded(page);
  const started = Date.now();
  await searchFor(page, "kim");
  assert.ok(Date.now() - started >= 180, "the list did not change before 200 ms");
  assert.equal(await status(page), '1 of 5000 reviews matches "kim"');
});

test("typing a word letter by letter filters once", async () => {
  const page = await site.open("/index.html");
  await loaded(page);
  await page.evaluate(() => {
    window.statusChanges = 0;
    new MutationObserver(() => window.statusChanges++).observe(document.querySelector("#reviews-status"), {
      childList: true,
      characterData: true,
      subtree: true,
    });
  });
  await page.getByLabel("Search reviews").pressSequentially("Reviewer 42", { delay: 40 });
  await page.waitForTimeout(500);
  assert.equal(await status(page), '111 of 5000 reviews match "Reviewer 42"');
  assert.equal(await page.evaluate(() => window.statusChanges), 1);
});

test("matches ignore case and accents, in authors and text", async () => {
  const page = await site.open("/index.html");
  await loaded(page);
  await searchFor(page, "JOSE");
  assert.deepEqual(await authors(page), ["José Álvarez"]);
  await searchFor(page, "creme brulee");
  assert.deepEqual(await authors(page), ["Kim"]);
  await searchFor(page, "lamp");
  assert.deepEqual(await authors(page), ["José Álvarez"]);
});

test("the markup of rich text is not searched", async () => {
  const page = await site.open("/index.html");
  await loaded(page);
  await searchFor(page, "script");
  assert.equal(await status(page), 'No reviews match "script"');
  assert.equal(await page.locator("#reviews article").count(), 0);
});

test("results are a feed of their own, scrolled to the top", async () => {
  const page = await site.open("/index.html");
  await loaded(page);
  await page.$eval("#reviews", (feed) => {
    feed.scrollTop = 120 * 3000;
  });
  await page.waitForFunction(() => document.querySelector('#reviews article[aria-posinset="3001"]'));
  await searchFor(page, "reviewer 42");
  assert.equal(await page.$eval("#reviews", (feed) => feed.scrollTop), 0);
  const first = page.locator("#reviews article").first();
  assert.equal(await first.getAttribute("aria-posinset"), "1");
  assert.equal(await first.getAttribute("aria-setsize"), "111");
  assert.equal(await page.$eval("#reviews", (feed) => feed.scrollHeight), 111 * 120);
  assert.deepEqual((await authors(page)).slice(0, 3), ["Reviewer 42", "Reviewer 420", "Reviewer 421"]);
});

test("clearing the search brings every review back", async () => {
  const page = await site.open("/index.html");
  await loaded(page);
  await searchFor(page, "kim");
  await searchFor(page, "  ");
  assert.equal(await status(page), "5000 reviews, average 3.0 out of 5");
  assert.equal(await page.locator("#reviews article").first().getAttribute("aria-setsize"), "5000");
});

test("open statistics follow the search", async () => {
  const page = await site.open("/index.html");
  await loaded(page);
  await page.locator("#stats-toggle").click();
  await page.locator("#stats table").waitFor();
  await searchFor(page, "reviewer 42");
  const counts = await page.$$eval("#stats tbody tr", (rows) => rows.map((tr) => tr.cells[1].textContent.trim()));
  assert.equal(counts.reduce((sum, n) => sum + Number(n), 0), 111);
  assertNoPageErrors(page);
});
