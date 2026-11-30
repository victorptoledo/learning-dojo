import assert from "node:assert/strict";
import { test } from "node:test";
import { openSite, assertAccessible, assertValidHtml, settle } from "dojo-web";

// A fake of the stage 1 API: the page each test sets, and the clicks it receives.
let current = { status: 200, page: { title: "My links", links: [] } };
const clicks = [];
const site = await openSite({
  routes: {
    "GET /api/page": () => (current.status === 200 ? { json: current.page } : { status: current.status, json: { title: "x", status: current.status } }),
    "POST /api/clicks": (request) => {
      clicks.push({ body: request.json(), type: request.headers["content-type"] });
      return { status: 204 };
    },
  },
});

const ADA = {
  title: "Ada's links",
  links: [
    { id: "l1", title: "Blog", url: "https://ada.example/blog", clicks: 3 },
    { id: "l2", title: "Talks", url: "http://ada.example/talks", clicks: 0 },
  ],
};

async function open(page = ADA, status = 200) {
  current = { status, page };
  const tab = await site.open("/index.html");
  await settle(tab, 100);
  return tab;
}

test("the HTML is valid", async () => {
  await assertValidHtml("index.html");
});

test("the title is the h1 and the document title", async () => {
  const page = await open();
  assert.equal(await page.getByRole("heading", { level: 1 }).innerText(), "Ada's links");
  assert.equal(await page.title(), "Ada's links");
});

test("one list item with a link per link, in order", async () => {
  const page = await open();
  const items = page.getByRole("listitem");
  assert.equal(await items.count(), 2);
  const blog = page.getByRole("link", { name: "Blog" });
  assert.equal(await blog.getAttribute("href"), "https://ada.example/blog");
  assert.equal(await page.getByRole("link", { name: "Talks" }).getAttribute("href"), "http://ada.example/talks");
  assert.deepEqual(await items.allInnerTexts(), ["Blog", "Talks"]);
});

test("an empty page says so", async () => {
  const page = await open({ title: "My links", links: [] });
  assert.equal(await page.getByRole("listitem").count(), 0);
  assert.equal((await page.getByRole("status").innerText()).trim(), "No links yet");
});

test("titles are text, never HTML", async () => {
  const page = await open({ title: "<b>Bold</b>", links: [{ id: "l9", title: '<img src=x onerror="window.hacked=1">', url: "https://x.example" }] });
  assert.equal(await page.locator("img, b").count(), 0, "no element was created from a title");
  assert.equal(await page.getByRole("link").innerText(), '<img src=x onerror="window.hacked=1">');
  assert.equal(await page.evaluate(() => window.hacked), undefined);
});

test("a link that is not http or https is shown without a link", async () => {
  const page = await open({ title: "t", links: [{ id: "l3", title: "Danger", url: "javascript:alert(1)" }] });
  assert.equal(await page.locator('a[href^="javascript"]').count(), 0);
  assert.equal(await page.getByRole("listitem").innerText(), "Danger");
});

test("a click is counted with a JSON POST before the browser leaves", async () => {
  const page = await open();
  await page.route("https://ada.example/**", (route) => route.fulfill({ status: 200, body: "elsewhere" }));
  clicks.length = 0;
  await page.getByRole("link", { name: "Blog" }).click();
  for (let i = 0; i < 40 && clicks.length === 0; i++) {
    await new Promise((resolve) => setTimeout(resolve, 50));
  }
  assert.equal(clicks.length, 1, "one POST /api/clicks");
  assert.deepEqual(clicks[0].body, { id: "l1" });
  assert.match(clicks[0].type ?? "", /^application\/json/);
});

test("when the API fails, an alert says so", async () => {
  const page = await open(ADA, 500);
  assert.equal((await page.getByRole("alert").innerText()).trim(), "Could not load the page");
  assert.equal(await page.getByRole("listitem").count(), 0);
});

test("axe-core finds no accessibility problems", async () => {
  const page = await open();
  await assertAccessible(page);
});
