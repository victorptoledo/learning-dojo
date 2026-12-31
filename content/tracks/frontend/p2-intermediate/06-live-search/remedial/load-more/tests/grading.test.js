import assert from "node:assert/strict";
import { test } from "node:test";
import { assertNoPageErrors, openSite } from "dojo-web";

const PAGES = {
  1: { posts: [{ id: 1, title: "One" }, { id: 2, title: "Two <b>bold</b>" }], nextPage: 2 },
  2: { posts: [{ id: 3, title: "Three" }], nextPage: 7 },
  7: { posts: [{ id: 4, title: "Four" }], nextPage: null },
};
let failing = new Set();
const site = await openSite({
  routes: {
    "GET /api/posts": ({ query }) =>
      failing.has(query.page) ? { status: 503, json: { error: "down" } } : { json: PAGES[query.page], delayMs: 250 },
  },
});
const asked = () => site.requests.filter((one) => one.path === "/api/posts").map((one) => one.query.page);
const look = async (page) => ({
  posts: await page.locator("#posts li").count(),
  status: await page.locator("#status").textContent(),
  button: await page.locator("#more").evaluate((one) => (one.hidden ? "hidden" : one.disabled ? "disabled" : one.textContent)),
});
const says = (page, text) => page.locator("#status", { hasText: text }).waitFor();

async function open(fail = []) {
  failing = new Set(fail);
  site.requests.length = 0;
  return site.open();
}

test("a click adds the page that the server named", async () => {
  const page = await open();
  await says(page, "2 posts");
  assert.deepEqual(await look(page), { posts: 2, status: "2 posts", button: "Load more" });
  await page.locator("#more").click();
  await says(page, "3 posts");
  await page.locator("#more").click();
  await says(page, "4 posts");
  assert.deepEqual(asked(), ["1", "2", "7"]);
  assert.deepEqual(await look(page), { posts: 4, status: "4 posts", button: "hidden" });
  assertNoPageErrors(page);
});

test("titles are text", async () => {
  const page = await open();
  await says(page, "2 posts");
  assert.deepEqual(await page.locator("#posts li").allTextContents(), ["One", "Two <b>bold</b>"]);
});

test("the button is off while a page is loading", async () => {
  const page = await open();
  assert.deepEqual(await look(page), { posts: 0, status: "Loading…", button: "disabled" });
  await says(page, "2 posts");
  await page.locator("#more").click();
  assert.deepEqual(await look(page), { posts: 2, status: "Loading…", button: "disabled" });
  await says(page, "3 posts");
});

test("a page that fails can be tried again", async () => {
  const page = await open(["2"]);
  await says(page, "2 posts");
  await page.locator("#more").click();
  await says(page, "Could not load the posts.");
  assert.deepEqual(await look(page), { posts: 2, status: "Could not load the posts.", button: "Try again" });
  failing = new Set();
  await page.getByRole("button", { name: "Try again" }).click();
  await says(page, "3 posts");
  assert.deepEqual(asked(), ["1", "2", "2"]);
  assert.deepEqual(await look(page), { posts: 3, status: "3 posts", button: "Load more" });
});

test("even the first page can be tried again", async () => {
  const page = await open(["1"]);
  await says(page, "Could not load the posts.");
  failing = new Set();
  await page.getByRole("button", { name: "Try again" }).click();
  await says(page, "2 posts");
});

test("fetchPage() throws with the status", async () => {
  const page = await open(["2"]);
  const out = await page.evaluate(async () => {
    const { fetchPage } = await import("/app.js");
    const good = await fetchPage(7);
    return [good.posts[0].title, await fetchPage(2).then(() => "no error", (error) => error.message)];
  });
  assert.equal(out[0], "Four");
  assert.match(out[1], /503/);
});
