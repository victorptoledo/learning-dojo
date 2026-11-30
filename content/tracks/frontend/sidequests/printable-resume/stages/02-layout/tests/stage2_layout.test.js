import assert from "node:assert/strict";
import { test } from "node:test";
import { openSite, assertAccessible, box, computed } from "dojo-web";

const site = await openSite();
const near = (a, b, tolerance = 2) => Math.abs(a - b) <= tolerance;

const noSideScroll = async (page, width) => {
  const scroll = await page.evaluate(() => document.documentElement.scrollWidth);
  assert.ok(scroll <= width, `the page is ${scroll}px wide at ${width}px: something overflows`);
};

test("border-box sizing, no body margin and a 16px base font", async () => {
  const page = await site.open("/index.html");
  assert.equal((await computed(page, "main", ["box-sizing"]))["box-sizing"], "border-box");
  assert.equal((await computed(page, "body", ["margin-top"]))["margin-top"], "0px");
  assert.equal((await computed(page, "body", ["font-size"]))["font-size"], "16px");
});

test("on a phone main comes first and the aside below it, both full width", async () => {
  const page = await site.open("/index.html", { width: 375, height: 800 });
  const main = await box(page, "main");
  const aside = await box(page, "aside");
  assert.ok(aside.y >= main.y + main.height - 1, "the aside is below main");
  assert.ok(near(main.x, aside.x) && near(main.width, aside.width), "same column");
  await noSideScroll(page, 375);
});

test("nothing overflows on a 320px screen, long links included", async () => {
  const page = await site.open("/index.html", { width: 320, height: 640 });
  await noSideScroll(page, 320);
});

test("on a desktop the aside is a left column a third wide, next to main", async () => {
  const page = await site.open("/index.html", { width: 1280, height: 900 });
  const main = await box(page, "main");
  const aside = await box(page, "aside");
  assert.ok(aside.x + aside.width <= main.x + 1, "the aside is to the left of main");
  assert.ok(near(aside.y, main.y, 4), "they start at the same height");
  const ratio = aside.width / (aside.width + main.width);
  assert.ok(ratio > 0.28 && ratio < 0.38, `the aside takes ${(ratio * 100).toFixed(0)}% of the two columns, about a third`);
});

test("on a desktop the header and footer span both columns", async () => {
  const page = await site.open("/index.html", { width: 1280, height: 900 });
  const header = await box(page, "header");
  const main = await box(page, "main");
  const aside = await box(page, "aside");
  const footer = await box(page, "footer");
  assert.ok(near(header.x, aside.x) && near(header.x + header.width, main.x + main.width), "the header spans both columns");
  assert.ok(near(footer.width, header.width), "the footer spans both columns");
  assert.ok(footer.y >= Math.max(main.y + main.height, aside.y + aside.height) - 1, "the footer is last");
});

test("the page is at most 60rem wide and centred", async () => {
  const page = await site.open("/index.html", { width: 1600, height: 900 });
  const header = await box(page, "header");
  const footer = await box(page, "footer");
  const left = header.x;
  const right = 1600 - (header.x + header.width);
  assert.ok(header.width <= 960, `the content is ${header.width}px wide`);
  assert.ok(near(left, right, 4), "centred");
  assert.ok(near(footer.x, header.x), "footer aligned with header");
});

test("at 900px the two columns have started", async () => {
  const page = await site.open("/index.html", { width: 900, height: 900 });
  const main = await box(page, "main");
  const aside = await box(page, "aside");
  assert.ok(aside.x + aside.width <= main.x + 1, "two columns from 900px");
  const below = await site.open("/index.html", { width: 899, height: 900 });
  const mainBelow = await box(below, "main");
  const asideBelow = await box(below, "aside");
  assert.ok(asideBelow.y >= mainBelow.y + mainBelow.height - 1, "one column below 900px");
});

test("still no accessibility problems with the styles", async () => {
  const page = await site.open("/index.html", { width: 1280, height: 900 });
  await assertAccessible(page);
});
