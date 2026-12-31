import assert from "node:assert/strict";
import { test } from "node:test";
import { assertAccessible, assertValidHtml, openSite } from "dojo-web";

const site = await openSite();
const rect = (locator) => locator.evaluate((element) => {
  const { x, y, width, height, right, bottom } = element.getBoundingClientRect();
  return { x, y, width, height, right, bottom, middle: y + height / 2 };
});
const LABELS = ["Name", "Phone", "Day", "Guests"];

test("each control has the right type and helps the browser fill it in", async () => {
  const page = await site.open();
  const found = await page.locator("form .field :is(input, select)").evaluateAll((all) =>
    all.map((one) => [one.name, one.type, one.getAttribute("autocomplete"), one.required]));
  assert.deepEqual(found, [
    ["name", "text", "name", true],
    ["phone", "tel", "tel", true],
    ["day", "date", null, true],
    ["guests", "select-one", null, false],
  ]);
  assert.deepEqual(await page.locator("select option").allTextContents(), ["2", "4", "6"]);
});

test("the hint is announced with the phone", async () => {
  const page = await site.open();
  const phone = page.getByLabel("Phone", { exact: true });
  assert.equal(await phone.getAttribute("aria-describedby"), "phone-hint");
  assert.equal(await page.locator(".field #phone-hint.hint").textContent(), "We only call if something changes.");
});

test("on a phone the labels are above the controls", async () => {
  const page = await site.open("/index.html", { width: 360 });
  for (const text of LABELS) {
    const label = await rect(page.locator("label", { hasText: text }));
    const control = await rect(page.getByLabel(text, { exact: true }));
    assert.ok(label.bottom <= control.y + 0.5, `${text}: the label is not above the control`);
    assert.ok(Math.abs(label.x - control.x) < 1, `${text}: different left edges`);
  }
});

test("from 40rem the label is on the left, in a column of 8rem", async () => {
  for (const width of [640, 1280]) {
    const page = await site.open("/index.html", { width });
    const starts = new Set();
    for (const text of LABELS) {
      const label = await rect(page.locator("label", { hasText: text }));
      const control = await rect(page.getByLabel(text, { exact: true }));
      assert.ok(label.y < control.bottom && control.y < label.bottom, `${text}: not on one row at ${width}px`);
      assert.ok(control.x - label.x >= 128, `${text}: the control starts too early at ${width}px`);
      starts.add(Math.round(control.x));
    }
    assert.equal(starts.size, 1, "the controls line up");
    const phone = await rect(page.getByLabel("Phone", { exact: true }));
    const hint = await rect(page.locator("#phone-hint"));
    assert.ok(hint.y >= phone.bottom - 0.5 && Math.abs(hint.x - phone.x) < 1, "the hint is under its control");
  }
  const page = await site.open("/index.html", { width: 639 });
  const label = await rect(page.locator("label", { hasText: "Name" }));
  assert.ok(label.bottom <= (await rect(page.getByLabel("Name", { exact: true }))).y + 0.5, "still a column at 639px");
});

test("everything is big enough for a thumb", async () => {
  const page = await site.open("/index.html", { width: 360 });
  const heights = await page.locator("form :is(input, select, button)").evaluateAll((all) =>
    all.map((one) => one.getBoundingClientRect().height));
  assert.equal(heights.length, 5, "four controls and a button");
  assert.ok(heights.every((height) => height >= 44), `heights: ${heights}`);
});

test("valid HTML, no accessibility problems, no scrollbar", async () => {
  await assertValidHtml("index.html");
  const page = await site.open("/index.html", { width: 320 });
  assert.equal(await page.getByRole("button", { name: "Book" }).count(), 1, "no button");
  await assertAccessible(page);
  assert.ok((await page.evaluate(() => document.documentElement.scrollWidth)) <= 320);
});
