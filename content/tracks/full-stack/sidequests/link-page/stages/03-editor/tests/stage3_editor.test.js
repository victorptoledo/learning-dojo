import assert from "node:assert/strict";
import { test } from "node:test";
import { openSite, assertAccessible, assertValidHtml, settle } from "dojo-web";

// A fake of the stage 1 API: it answers PUT with the next reply the test queued, or saves.
let page = { title: "My links", links: [] };
const puts = [];
let nextReply = null;
const site = await openSite({
  routes: {
    "GET /api/page": () => ({ json: page }),
    "PUT /api/page": (request) => {
      const body = request.json();
      puts.push(body);
      if (nextReply) {
        const reply = nextReply;
        nextReply = null;
        return reply;
      }
      let n = 100;
      page = { title: body.title, links: body.links.map((l) => ({ id: l.id ?? `l${n++}`, title: l.title, url: l.url, clicks: 0 })) };
      return { json: page };
    },
  },
});

const ADA = {
  title: "Ada's links",
  links: [
    { id: "l1", title: "Blog", url: "https://ada.example/blog", clicks: 3 },
    { id: "l2", title: "Talks", url: "https://ada.example/talks", clicks: 1 },
  ],
};

async function open(start = ADA) {
  page = structuredClone(start);
  puts.length = 0;
  nextReply = null;
  const tab = await site.open("/edit.html");
  await settle(tab, 100);
  return tab;
}

async function save(tab) {
  const before = puts.length;
  await tab.getByRole("button", { name: "Save" }).click();
  for (let i = 0; i < 40 && puts.length === before; i++) {
    await new Promise((resolve) => setTimeout(resolve, 25));
  }
  await settle(tab, 100);
  return puts.at(-1);
}

test("the HTML is valid", async () => {
  await assertValidHtml("edit.html");
});

test("the form opens with the saved page", async () => {
  const tab = await open();
  assert.equal(await tab.getByLabel("Page title").inputValue(), "Ada's links");
  assert.equal(await tab.getByLabel("Title of link 1").inputValue(), "Blog");
  assert.equal(await tab.getByLabel("URL of link 2").inputValue(), "https://ada.example/talks");
});

test("saving PUTs the whole page, ids kept for existing links", async () => {
  const tab = await open();
  await tab.getByLabel("Title of link 2").fill("Conference talks");
  const body = await save(tab);
  assert.deepEqual(body, {
    title: "Ada's links",
    links: [
      { id: "l1", title: "Blog", url: "https://ada.example/blog" },
      { id: "l2", title: "Conference talks", url: "https://ada.example/talks" },
    ],
  });
  assert.equal((await tab.getByRole("status").innerText()).trim(), "Saved");
});

test("a new link is sent without an id and gets the id the API gives", async () => {
  const tab = await open();
  await tab.getByRole("button", { name: "Add link" }).click();
  await tab.getByLabel("Title of link 3").fill("Shop");
  await tab.getByLabel("URL of link 3").fill("https://ada.example/shop");
  const body = await save(tab);
  assert.deepEqual(body.links[2], { title: "Shop", url: "https://ada.example/shop" });
  const again = await save(tab);
  assert.equal(again.links[2].id, "l100", "the next save sends the id from the answer");
});

test("remove and move up change the order that is saved", async () => {
  const tab = await open({ title: "t", links: [...ADA.links, { id: "l3", title: "Shop", url: "https://ada.example/shop", clicks: 0 }] });
  await tab.getByRole("button", { name: "Move link 3 up" }).click();
  await tab.getByRole("button", { name: "Remove link 1" }).click();
  const body = await save(tab);
  assert.deepEqual(body.links.map((l) => l.id), ["l3", "l2"]);
});

test("edits survive moving a row", async () => {
  const tab = await open();
  await tab.getByLabel("Title of link 2").fill("Edited");
  await tab.getByRole("button", { name: "Move link 2 up" }).click();
  assert.equal(await tab.getByLabel("Title of link 1").inputValue(), "Edited");
});

test("the API's errors appear under their fields, and the first one gets the focus", async () => {
  const tab = await open();
  nextReply = {
    status: 400,
    headers: { "content-type": "application/problem+json" },
    json: {
      type: "about:blank",
      title: "Invalid page",
      status: 400,
      errors: [
        { pointer: "/links/1/url", detail: "must be an http or https URL" },
        { pointer: "/title", detail: "must be 1 to 60 characters" },
      ],
    },
  };
  await save(tab);
  const url = tab.getByLabel("URL of link 2");
  const title = tab.getByLabel("Page title");
  assert.equal(await url.getAttribute("aria-invalid"), "true");
  assert.equal(await title.getAttribute("aria-invalid"), "true");
  const described = await url.getAttribute("aria-describedby");
  assert.ok(described, "the URL field points at its message with aria-describedby");
  assert.equal((await tab.locator(`#${described}`).innerText()).trim(), "must be an http or https URL");
  assert.equal(await tab.getByLabel("URL of link 1").getAttribute("aria-invalid"), null);
  assert.equal(await tab.evaluate(() => document.activeElement?.getAttribute("aria-label") ?? document.activeElement?.id), await url.evaluate((el) => el.getAttribute("aria-label") ?? el.id), "the first error of the answer has the focus");
  assert.notEqual((await tab.getByRole("status").innerText()).trim(), "Saved");
});

test("errors are cleared on the next save", async () => {
  const tab = await open();
  nextReply = { status: 400, json: { status: 400, title: "Invalid page", errors: [{ pointer: "/title", detail: "must be 1 to 60 characters" }] } };
  await save(tab);
  await save(tab);
  assert.equal(await tab.getByLabel("Page title").getAttribute("aria-invalid"), null);
  assert.equal((await tab.getByRole("status").innerText()).trim(), "Saved");
});

test("axe-core finds no accessibility problems, with errors shown too", async () => {
  const tab = await open();
  await assertAccessible(tab);
  nextReply = { status: 400, json: { status: 400, title: "Invalid page", errors: [{ pointer: "/links/0/title", detail: "must be 1 to 80 characters" }] } };
  await save(tab);
  await assertAccessible(tab);
});
