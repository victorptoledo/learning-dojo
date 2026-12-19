import assert from "node:assert/strict";
import { test } from "node:test";
import { openSite, assertAccessible, assertNoPageErrors } from "dojo-web";

const reviews = Array.from({ length: 40 }, (_, i) => ({
  id: i + 1,
  author: `Reviewer ${i + 1}`,
  rating: (i % 5) + 1,
  body: `Review number ${i + 1}.`,
  helpful: i === 0 ? 12 : 0,
}));

// The server's side of the vote: a mode the tests switch, a delay to watch the optimistic update.
const server = { mode: "ok", delayMs: 300, counts: new Map([[1, 12]]) };
const site = await openSite({
  routes: {
    "GET /api/reviews": () => ({
      json: reviews,
      headers: { "set-cookie": "csrf=t0k3n%2Fx; Path=/; SameSite=Strict" },
    }),
    "POST /api/reviews/helpful": (request) => {
      if (server.mode === "fail") return { status: 500, delayMs: server.delayMs, json: { title: "boom" } };
      if (request.headers["x-csrf-token"] !== "t0k3n/x") return { status: 403, delayMs: server.delayMs, json: { title: "bad token" } };
      const { id, helpful } = request.json();
      const count = (server.counts.get(id) ?? 0) + (helpful ? 1 : -1) + (server.mode === "busy" ? 5 : 0);
      server.counts.set(id, count);
      return { delayMs: server.delayMs, json: { id, helpful: count } };
    },
  },
});

async function opened() {
  server.mode = "ok";
  server.counts = new Map([[1, 12]]);
  const page = await site.open("/index.html");
  await page.waitForFunction(() => document.querySelector("#reviews").getAttribute("aria-busy") === "false");
  return page;
}
const button = (page, n) => page.getByRole("article", { name: `Reviewer ${n}`, exact: true }).getByRole("button");
const votes = () => site.requests.filter((r) => r.method === "POST" && r.path === "/api/reviews/helpful");

test("every review has a Helpful toggle button with its count", async () => {
  const page = await opened();
  const first = button(page, 1);
  assert.equal((await first.textContent()).trim(), "Helpful (12)");
  assert.equal(await first.getAttribute("aria-pressed"), "false");
  assert.equal(await first.getAttribute("type"), "button");
  assert.equal((await button(page, 2).textContent()).trim(), "Helpful (0)");
  await assertAccessible(page);
  assertNoPageErrors(page);
});

test("a vote shows at once, then takes the server's count", async () => {
  const page = await opened();
  const before = votes().length;
  server.mode = "busy";
  await button(page, 1).click();
  assert.equal(await button(page, 1).getAttribute("aria-pressed"), "true");
  assert.equal((await button(page, 1).textContent()).trim(), "Helpful (13)", "optimistic, before the answer");
  await page.waitForFunction(() => document.querySelector('button.helpful[data-id="1"]')?.textContent.trim() === "Helpful (18)");
  const sent = votes().slice(before);
  assert.equal(sent.length, 1);
  assert.deepEqual(JSON.parse(sent[0].body), { id: 1, helpful: true });
  assert.match(sent[0].headers["content-type"], /^application\/json/);
  assert.equal(sent[0].headers["x-csrf-token"], "t0k3n/x", "the cookie's token, decoded, in a header");
});

test("a second click takes the vote back", async () => {
  const page = await opened();
  const before = votes().length;
  await button(page, 2).click();
  await page.waitForFunction(() => document.querySelector('button.helpful[data-id="2"]')?.textContent.trim() === "Helpful (1)");
  await page.waitForTimeout(350);
  await button(page, 2).click();
  assert.equal(await button(page, 2).getAttribute("aria-pressed"), "false");
  await page.waitForTimeout(400);
  assert.equal((await button(page, 2).textContent()).trim(), "Helpful (0)");
  assert.deepEqual(votes().slice(before).map((r) => JSON.parse(r.body).helpful), [true, false]);
});

test("clicks while a vote is on its way are ignored", async () => {
  const page = await opened();
  const before = votes().length;
  await button(page, 3).click();
  await button(page, 3).click();
  await button(page, 3).click();
  await page.waitForTimeout(450);
  assert.equal(votes().length - before, 1);
  assert.equal(await button(page, 3).getAttribute("aria-pressed"), "true");
});

test("a failed vote is rolled back and said", async () => {
  const page = await opened();
  server.mode = "fail";
  await button(page, 1).click();
  assert.equal(await button(page, 1).getAttribute("aria-pressed"), "true");
  await page.waitForFunction(() => document.querySelector('button.helpful[data-id="1"]')?.getAttribute("aria-pressed") === "false");
  assert.equal((await button(page, 1).textContent()).trim(), "Helpful (12)");
  assert.equal((await page.locator("#reviews-status").textContent()).trim(), "Your vote could not be saved. Try again.");
});

test("a refused token asks for a reload", async () => {
  const page = await opened();
  await page.context().addCookies([{ name: "csrf", value: "stale", url: site.url("/") }]);
  await button(page, 4).click();
  await page.waitForFunction(() => document.querySelector('button.helpful[data-id="4"]')?.getAttribute("aria-pressed") === "false");
  assert.equal((await page.locator("#reviews-status").textContent()).trim(), "Your session has expired. Reload the page to vote.");
});

test("a vote survives its row being thrown away and built again", async () => {
  const page = await opened();
  await button(page, 1).click();
  await page.waitForTimeout(400);
  await page.$eval("#reviews", (feed) => {
    feed.scrollTop = 120 * 35;
  });
  await page.waitForFunction(() => !document.querySelector('button.helpful[data-id="1"]'));
  await page.$eval("#reviews", (feed) => {
    feed.scrollTop = 0;
  });
  await page.waitForFunction(() => document.querySelector('button.helpful[data-id="1"]'));
  assert.equal(await button(page, 1).getAttribute("aria-pressed"), "true");
  assert.equal((await button(page, 1).textContent()).trim(), "Helpful (13)");
});
