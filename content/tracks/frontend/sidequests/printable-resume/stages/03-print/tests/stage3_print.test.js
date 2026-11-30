import assert from "node:assert/strict";
import { test } from "node:test";
import { readFile } from "node:fs/promises";
import { openSite, box, computed } from "dojo-web";

const site = await openSite();
const near = (a, b, tolerance = 2) => Math.abs(a - b) <= tolerance;

async function printed(width = 1280) {
  const page = await site.open("/index.html", { width, height: 900 });
  await page.emulateMedia({ media: "print" });
  return page;
}

test("the screen layout is unchanged", async () => {
  const page = await site.open("/index.html", { width: 1280, height: 900 });
  assert.ok(await page.locator("#print").isVisible(), "the Print button shows on screen");
  const main = await box(page, "main");
  const aside = await box(page, "aside");
  assert.ok(aside.x + aside.width <= main.x + 1, "two columns on screen");
});

test("the Print button is not printed", async () => {
  const page = await printed();
  assert.equal(await page.locator("#print").isVisible(), false);
});

test("printed text is black on white", async () => {
  const page = await printed();
  const body = await computed(page, "body", ["color", "background-color"]);
  assert.equal(body.color, "rgb(0, 0, 0)");
  assert.ok(["rgb(255, 255, 255)", "rgba(0, 0, 0, 0)"].includes(body["background-color"]), `background ${body["background-color"]}`);
  const link = await computed(page, 'aside a[href^="mailto:"]', ["color"]);
  assert.equal(link.color, "rgb(0, 0, 0)", "links print black too");
});

test("printed in one column, contact and skills before the experience", async () => {
  const page = await printed();
  const main = await box(page, "main");
  const aside = await box(page, "aside");
  assert.ok(near(main.x, aside.x) && near(main.width, aside.width), "one column on paper");
  assert.ok(main.y >= aside.y + aside.height - 1, "the aside comes first on paper");
});

test("web links print their address after them", async () => {
  const page = await printed();
  const after = await page.$eval('a[href^="https://"]', (a) => getComputedStyle(a, "::after").content);
  assert.match(after, /attr\(href\)|https:\/\/github\.com\/ana-example/, `::after content is ${after}`);
  const mail = await page.$eval('a[href^="mailto:"]', (a) => getComputedStyle(a, "::after").content);
  assert.ok(["none", "normal"].includes(mail), "mail and phone links show their text only");
});

test("a job never breaks across pages and headings stay with their text", async () => {
  const page = await printed();
  assert.equal((await computed(page, "main article", ["break-inside"]))["break-inside"], "avoid");
  assert.equal((await computed(page, "main h2", ["break-after"]))["break-after"], "avoid");
  assert.equal((await computed(page, "main h3", ["break-after"]))["break-after"], "avoid");
});

test("the page is A4 with margins", async () => {
  const css = await readFile("style.css", "utf8");
  assert.match(css, /@page\s*\{[^}]*size:\s*A4/i, "an @page rule with size: A4");
  assert.match(css, /@page\s*\{[^}]*margin:/i, "and a margin");
});

test("the PDF is one or two A4 pages", async () => {
  const page = await printed();
  const pdf = await page.pdf({ preferCSSPageSize: true });
  const pages = (pdf.toString("latin1").match(/\/Type\s*\/Page[^s]/g) || []).length;
  assert.ok(pages >= 1 && pages <= 2, `the printout is ${pages} pages`);
});
