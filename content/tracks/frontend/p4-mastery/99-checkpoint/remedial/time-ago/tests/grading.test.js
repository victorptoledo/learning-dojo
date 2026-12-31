import assert from "node:assert/strict";
import { test } from "node:test";
import { assertNoPageErrors, openSite } from "dojo-web";

const site = await openSite();

/** A page with a stopped clock and one element whose date is `minutes` from now. */
async function open(minutes) {
  const page = await site.open("/index.html", { clock: true });
  if (minutes !== undefined) {
    await page.evaluate((minutes) => {
      const when = new Date(Date.now() + minutes * 60_000).toISOString();
      document.querySelector("#spot").innerHTML = `<time-ago id="it" datetime="${when}">the exact date</time-ago>`;
    }, minutes);
  }
  return page;
}
const text = (page, id = "it") => page.locator(`#${id}`).textContent();

test("relative() picks the unit and cuts the rest", async () => {
  const page = await open();
  const out = await page.evaluate(async () => {
    const { relative } = await import("/time-ago.js");
    const minute = 60_000;
    return [0, -59_999, 59_999, -minute, -119_999, -59.9 * minute, -60 * minute, 23.9 * 60 * minute, -24 * 60 * minute, -50 * 60 * minute, -40 * 24 * 60 * minute]
      .map((ms) => relative(ms, "en"));
  });
  assert.deepEqual(out, ["now", "now", "now", "1 minute ago", "1 minute ago", "59 minutes ago", "1 hour ago", "in 23 hours", "yesterday", "2 days ago", "40 days ago"]);
});

test("the text is replaced and the exact date stays in the title", async () => {
  const page = await open(-5);
  assert.equal(await text(page), "5 minutes ago");
  assert.equal(await page.locator("#it").getAttribute("title"), "the exact date");
  assertNoPageErrors(page);
});

test("the language is the one of the page", async () => {
  const page = await open();
  await page.evaluate(() => {
    document.documentElement.lang = "pt-BR";
    const when = new Date(Date.now() - 3 * 3_600_000).toISOString();
    document.querySelector("#spot").innerHTML = `<time-ago id="it" datetime="${when}">x</time-ago>`;
  });
  assert.equal(await text(page), "há 3 horas");
});

test("it refreshes every minute and keeps the title", async () => {
  const page = await open(-5);
  await page.clock.runFor(60_000);
  assert.equal(await text(page), "6 minutes ago");
  await page.clock.runFor(120_000);
  assert.equal(await text(page), "8 minutes ago");
  assert.equal(await page.locator("#it").getAttribute("title"), "the exact date");
});

test("one timer while it is in the page, none after", async () => {
  const page = await open();
  const out = await page.evaluate(() => {
    let running = 0;
    const [start, stop] = [window.setInterval, window.clearInterval];
    const known = new Set();
    window.setInterval = (...args) => {
      const id = start(...args);
      known.add(id);
      running += 1;
      return id;
    };
    window.clearInterval = (id) => {
      if (known.delete(id)) running -= 1;
      stop(id);
    };
    const element = document.createElement("time-ago");
    element.setAttribute("datetime", new Date(Date.now() - 300_000).toISOString());
    const seen = [running];
    document.querySelector("#spot").append(element);
    seen.push(running);
    document.querySelector("main").append(element);
    seen.push(running);
    element.remove();
    seen.push(running);
    return seen;
  });
  assert.deepEqual(out, [0, 1, 1, 0]);
});

test("a new date shows at once", async () => {
  const page = await open(-5);
  await page.evaluate(() => {
    document.querySelector("#it").setAttribute("datetime", new Date(Date.now() - 2 * 3_600_000).toISOString());
  });
  assert.equal(await text(page), "2 hours ago");
});

test("a bad date leaves the server's text alone", async () => {
  const page = await open(-5);
  assert.equal(await text(page), "5 minutes ago", "a good date must work first");
  assert.equal(await text(page, "broken"), "one day");
  await page.clock.runFor(60_000);
  assert.equal(await text(page, "broken"), "one day");
  assertNoPageErrors(page);
});
