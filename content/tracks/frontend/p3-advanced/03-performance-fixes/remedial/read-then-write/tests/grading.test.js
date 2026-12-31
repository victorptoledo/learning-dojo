import assert from "node:assert/strict";
import { test } from "node:test";
import { assertNoPageErrors, openSite } from "dojo-web";

const site = await openSite();

/** Runs equalHeights() `times` times and returns the final heights and the order of reads (R) and writes (W). */
async function run(page, times = 1) {
  return page.evaluate(async (times) => {
    const { equalHeights } = await import("/app.js");
    const cards = document.querySelectorAll(".card");
    const log = [];
    const seen = new MutationObserver(() => {});
    for (const card of cards) seen.observe(card, { attributes: true });
    // Writes seen so far go in the log before each read.
    const flush = () => log.push(...seen.takeRecords().map(() => "W"));
    const real = Object.getOwnPropertyDescriptor(HTMLElement.prototype, "offsetHeight");
    const rect = Element.prototype.getBoundingClientRect;
    Object.defineProperty(HTMLElement.prototype, "offsetHeight", {
      configurable: true,
      get() {
        flush();
        log.push("R");
        return real.get.call(this);
      },
    });
    Element.prototype.getBoundingClientRect = function () {
      flush();
      log.push("R");
      return rect.call(this);
    };
    for (let i = 0; i < times; i += 1) {
      flush();
      log.push("|");
      equalHeights(cards);
    }
    flush();
    Object.defineProperty(HTMLElement.prototype, "offsetHeight", real);
    Element.prototype.getBoundingClientRect = rect;
    return { log: log.join(""), heights: [...cards].map((card) => card.offsetHeight) };
  }, times);
}

test("all cards are as tall as the tallest", async () => {
  const page = await site.open();
  const { heights, log } = await run(page);
  assert.deepEqual(heights, [60, 60, 60, 60]);
  assert.match(log, /^\|W*R+W+$/, `reads and writes were mixed: ${log}`);
  assertNoPageErrors(page);
});

test("the second run is just as calm", async () => {
  const page = await site.open();
  const { log } = await run(page, 2);
  assert.match(log, /^\|W*R+W+\|W+R+W+$/, `reads and writes were mixed: ${log}`);
  assert.ok(log.split("R").length - 1 <= 8, `too many reads: ${log}`);
});

test("cards shrink again when their text gets shorter", async () => {
  const page = await site.open();
  await run(page);
  await page.evaluate(() => {
    document.querySelectorAll(".card")[2].textContent = "Short";
  });
  const { heights, log } = await run(page);
  assert.deepEqual(heights, [40, 40, 40, 40]);
  assert.match(log, /^\|W+R+W+$/, `reads and writes were mixed: ${log}`);
});

test("the rows reach the page in one change", async () => {
  const page = await site.open();
  const out = await page.evaluate(async () => {
    const { showRows } = await import("/app.js");
    const list = document.querySelector("#rows");
    const seen = new MutationObserver(() => {});
    seen.observe(list, { childList: true, subtree: true });
    showRows(list, Array.from({ length: 300 }, (_, i) => `row ${i}`));
    const changes = seen.takeRecords().length;
    return { changes, count: list.children.length, last: list.lastElementChild.textContent };
  });
  assert.deepEqual(out, { changes: 1, count: 300, last: "row 299" });
});

test("a name is text, and an empty list empties the page", async () => {
  const page = await site.open();
  const out = await page.evaluate(async () => {
    const { showRows } = await import("/app.js");
    const list = document.querySelector("#rows");
    showRows(list, ["<b>Bo</b>", "Fish & chips"]);
    const texts = [...list.children].map((one) => one.textContent);
    showRows(list, []);
    return { texts, left: list.children.length };
  });
  assert.deepEqual(out, { texts: ["<b>Bo</b>", "Fish & chips"], left: 0 });
});
