import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";
import { computed, openSite } from "dojo-web";

const site = await openSite();
const near = (a, b, message) => assert.ok(Math.abs(a - b) < 1, `${message}: ${a} instead of ${b}`);

/** The boxes of the square photos, the wide one, and how wide the page scrolls. */
async function measure(width) {
  const page = await site.open("/index.html", { width });
  return page.evaluate(() => {
    const box = (element) => {
      const { x, y, width, height } = element.getBoundingClientRect();
      return { x, y, width, height };
    };
    const small = [...document.querySelectorAll(".wall img:not(.wide)")].map(box);
    return {
      small,
      columns: small.filter((one) => one.y === small[0].y).length,
      wide: box(document.querySelector(".wide")),
      scroll: document.documentElement.scrollWidth,
    };
  });
}

test("as many columns as fit, with a 1rem gap", async () => {
  for (const [width, columns] of [[320, 1], [400, 2], [607, 2], [608, 3], [832, 4], [1100, 5]]) {
    const at = await measure(width);
    assert.equal(at.columns, columns, `columns at ${width}px`);
    near(at.small[0].width, (width - 16 * (columns - 1)) / columns, `photo width at ${width}px`);
  }
});

test("the gap is the same between rows", async () => {
  const { small } = await measure(608);
  near(small[1].x - small[0].x - small[0].width, 16, "gap between columns");
  near(small[3].y - small[0].y - small[0].height, 16, "gap between rows");
});

test("photos are square and cut, not stretched", async () => {
  for (const width of [320, 832]) {
    const { small } = await measure(width);
    for (const one of small) near(one.height, one.width, `height at ${width}px`);
  }
  const page = await site.open();
  assert.equal((await computed(page, ".wall img:not(.wide)", ["object-fit"]))["object-fit"], "cover");
});

test("the wide photo takes the whole first row at 16 / 6", async () => {
  for (const width of [320, 832]) {
    const { wide, small } = await measure(width);
    near(wide.width, width, `width of the wide photo at ${width}px`);
    near(wide.height, (width * 6) / 16, `height of the wide photo at ${width}px`);
    assert.ok(small[0].y >= wide.y + wide.height, "the other photos start below it");
  }
});

test("no scrollbar, even on a watch", async () => {
  for (const width of [150, 320, 832]) {
    const { scroll, small } = await measure(width);
    assert.ok(scroll <= width, `the page is ${scroll}px wide in a ${width}px window`);
    if (width === 150) near(small[0].width, 150, "photo width at 150px");
  }
});

test("the bar stays at the top while the page scrolls", async () => {
  const page = await site.open("/index.html", { width: 320, height: 500 });
  await page.evaluate(() => window.scrollTo(0, 900));
  assert.equal(await page.evaluate(() => window.scrollY), 900);
  assert.equal(await page.locator(".bar").evaluate((bar) => bar.getBoundingClientRect().y), 0);
});

test("no media query was needed", async () => {
  const css = readFileSync("style.css", "utf8").replace(/\/\*[\s\S]*?\*\//g, "");
  assert.match(css, /auto-(fill|fit)/, "let the grid count the columns");
  assert.doesNotMatch(css, /@media|@container/);
});
