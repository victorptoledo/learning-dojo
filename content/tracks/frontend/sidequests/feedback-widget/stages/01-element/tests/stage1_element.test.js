import assert from "node:assert/strict";
import { test } from "node:test";
import { openSite, assertAccessible, assertNoPageErrors, assertValidHtml } from "dojo-web";

const site = await openSite();

async function ready(page) {
  await page.waitForFunction(() => customElements.get("star-rating") && document.querySelector("star-rating").shadowRoot);
  return page.getByRole("radiogroup", { name: "Overall rating" });
}
const checked = (page) =>
  page.$eval("star-rating", (el) => [...el.shadowRoot.querySelectorAll('[role="radio"]')].map((r) => r.getAttribute("aria-checked")));
const tabStops = (page) =>
  page.$eval("star-rating", (el) => [...el.shadowRoot.querySelectorAll('[role="radio"]')].map((r) => r.tabIndex));
async function countChanges(page) {
  await page.evaluate(() => {
    window.changes = [];
    document.addEventListener("change", (event) => {
      if (event.target.localName === "star-rating") window.changes.push([event.target.value, event.bubbles, event.composed]);
    });
  });
}
const changes = (page) => page.evaluate(() => window.changes);
const current = (page) => page.$eval("star-rating", (el) => [el.value, el.getAttribute("value")]);

test("the HTML is valid and the page is accessible", async () => {
  await assertValidHtml("index.html");
  const page = await site.open("/index.html");
  await ready(page);
  await assertAccessible(page);
});

test("<star-rating> is a custom element with an open shadow root and a radio group", async () => {
  const page = await site.open("/index.html");
  const group = await ready(page);
  assert.equal(await group.count(), 1);
  const names = await group.getByRole("radio").evaluateAll((all) => all.map((r) => r.getAttribute("aria-label")));
  assert.deepEqual(names, ["1 star", "2 stars", "3 stars", "4 stars", "5 stars"]);
  assert.deepEqual(await checked(page), ["false", "false", "false", "false", "false"]);
  assert.deepEqual(await tabStops(page), [0, -1, -1, -1, -1], "one tab stop, on the first star while nothing is chosen");
  assert.deepEqual(await current(page), [0, null]);
});

test("clicking a star chooses it and fires one change event", async () => {
  const page = await site.open("/index.html");
  const group = await ready(page);
  await countChanges(page);
  await group.getByRole("radio", { name: "4 stars" }).click();
  assert.deepEqual(await checked(page), ["false", "false", "false", "true", "false"]);
  assert.deepEqual(await tabStops(page), [-1, -1, -1, 0, -1]);
  assert.deepEqual(await current(page), [4, "4"]);
  await group.getByRole("radio", { name: "4 stars" }).click();
  assert.deepEqual(await changes(page), [[4, true, true]], "bubbles and composed, once");
});

test("the keyboard moves through the stars", async () => {
  const page = await site.open("/index.html");
  const group = await ready(page);
  await countChanges(page);
  await page.getByLabel("Your name").focus();
  await page.keyboard.press("Tab");
  assert.equal(await page.evaluate(() => document.activeElement.localName), "star-rating", "Tab reaches the stars");
  await page.keyboard.press("ArrowRight");
  assert.deepEqual(await current(page), [1, "1"]);
  await page.keyboard.press("End");
  assert.deepEqual(await current(page), [5, "5"]);
  await page.keyboard.press("ArrowLeft");
  await page.keyboard.press("ArrowDown");
  assert.deepEqual(await current(page), [3, "3"]);
  await page.keyboard.press("ArrowUp");
  assert.deepEqual(await current(page), [4, "4"]);
  await page.keyboard.press("Home");
  await page.keyboard.press("ArrowLeft");
  assert.deepEqual(await current(page), [1, "1"]);
  assert.equal(await group.getByRole("radio", { name: "1 star" }).evaluate((r) => r === r.getRootNode().activeElement), true, "focus follows the choice");
  assert.deepEqual((await changes(page)).map(([v]) => v), [1, 5, 4, 3, 4, 1]);
});

test("value and max work as properties and attributes, without change events", async () => {
  const page = await site.open("/index.html");
  await ready(page);
  await countChanges(page);
  await page.$eval("star-rating", (el) => {
    el.value = 2;
  });
  assert.deepEqual(await current(page), [2, "2"]);
  assert.deepEqual(await checked(page), ["false", "true", "false", "false", "false"]);
  await page.$eval("star-rating", (el) => el.setAttribute("max", "3"));
  assert.equal((await checked(page)).length, 3);
  await page.$eval("star-rating", (el) => {
    el.value = 9;
  });
  assert.deepEqual(await current(page), [3, "3"]);
  await page.$eval("star-rating", (el) => el.setAttribute("value", "-4"));
  assert.equal((await current(page))[0], 0);
  assert.deepEqual(await changes(page), []);
});

test("a second element works on its own", async () => {
  const page = await site.open("/index.html");
  await ready(page);
  await page.evaluate(() => {
    const other = document.createElement("star-rating");
    other.setAttribute("label", "Delivery");
    other.setAttribute("max", "4");
    other.setAttribute("value", "2");
    document.querySelector(".rating").append(other);
  });
  const delivery = page.getByRole("radiogroup", { name: "Delivery" });
  assert.equal(await delivery.getByRole("radio").count(), 4);
  assert.equal(await delivery.getByRole("radio", { name: "2 stars" }).getAttribute("aria-checked"), "true");
  await delivery.getByRole("radio", { name: "3 stars" }).click();
  assert.deepEqual(await current(page), [0, null], "the first element did not change");
  assertNoPageErrors(page);
});
