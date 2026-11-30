import assert from "node:assert/strict";
import { test } from "node:test";
import { openSite, assertAccessible, assertValidHtml } from "dojo-web";

const site = await openSite();

const texts = (page, selector) => page.locator(selector).allInnerTexts().then((all) => all.map((t) => t.trim()));

test("the HTML is valid", async () => {
  await assertValidHtml("index.html");
});

test("axe-core finds no accessibility problems", async () => {
  const page = await site.open("/index.html");
  await assertAccessible(page);
});

test("the document says its language and whose resume it is", async () => {
  const page = await site.open("/index.html");
  assert.equal(await page.locator("html").getAttribute("lang"), "en");
  assert.match(await page.title(), /Ana Ribeiro/);
});

test("one banner with the name as the only h1, one main, one complementary, one contentinfo", async () => {
  const page = await site.open("/index.html");
  for (const role of ["banner", "main", "complementary", "contentinfo"]) {
    assert.equal(await page.getByRole(role).count(), 1, `one ${role} landmark`);
  }
  assert.deepEqual(await texts(page, "h1"), ["Ana Ribeiro"]);
  assert.equal(await page.getByRole("banner").getByRole("heading", { level: 1 }).count(), 1, "the h1 is in the header");
});

test("main holds Experience and Education as h2, in that order", async () => {
  const page = await site.open("/index.html");
  assert.deepEqual(await texts(page, "main h2"), ["Experience", "Education"]);
});

test("the aside holds Contact and Skills as h2", async () => {
  const page = await site.open("/index.html");
  assert.deepEqual(await texts(page, "aside h2"), ["Contact", "Skills"]);
});

test("each job is an article with its title as h3", async () => {
  const page = await site.open("/index.html");
  assert.equal(await page.locator("main article").count(), 3, "three articles");
  assert.deepEqual(await texts(page, "main article h3"), [
    "Staff engineer, Payments",
    "Senior engineer, Platform",
    "Software engineer",
  ]);
});

test("every date is a time element with a machine-readable datetime", async () => {
  const page = await site.open("/index.html");
  const dates = await page.$$eval("time", (all) => all.map((t) => [t.getAttribute("datetime"), t.textContent.trim()]));
  const values = dates.map(([datetime]) => datetime);
  for (const wanted of ["2023-03", "2019-08", "2023-02", "2016-01", "2019-07", "2015", "2026-11"]) {
    assert.ok(values.includes(wanted), `a <time datetime="${wanted}"> (found: ${values.join(", ")})`);
  }
  for (const [datetime] of dates) {
    assert.match(datetime ?? "", /^\d{4}(-\d{2})?$/, `datetime="${datetime}" is YYYY or YYYY-MM`);
  }
});

test("the contact is an address with mail, phone and web links", async () => {
  const page = await site.open("/index.html");
  const address = page.locator("aside address");
  assert.equal(await address.count(), 1, "one <address> in the aside");
  assert.equal(await address.locator('a[href="mailto:ana.ribeiro@example.com"]').count(), 1, "a mailto: link");
  assert.equal(await address.locator('a[href="tel:+551155550100"]').count(), 1, "a tel: link with the number in E.164 (+551155550100)");
  assert.equal(await address.locator('a[href="https://github.com/ana-example"]').count(), 1, "a link to the profile");
});

test("the skills are a list of six items", async () => {
  const page = await site.open("/index.html");
  assert.deepEqual(await texts(page, "aside ul > li"), [
    "Go",
    "Python",
    "PostgreSQL",
    "Kubernetes",
    "Observability",
    "Mentoring",
  ]);
});

test("Print is a real button that opens the print dialog", async () => {
  const page = await site.open("/index.html");
  const button = page.getByRole("button", { name: "Print" });
  assert.equal(await button.count(), 1, "a <button> named Print");
  assert.equal(await button.getAttribute("type"), "button");
  await page.evaluate(() => {
    window.__printed = 0;
    window.print = () => {
      window.__printed += 1;
    };
  });
  await button.press("Enter");
  assert.equal(await page.evaluate(() => window.__printed), 1, "pressing it calls window.print()");
});
