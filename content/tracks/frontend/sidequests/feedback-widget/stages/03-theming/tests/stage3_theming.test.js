import assert from "node:assert/strict";
import { test } from "node:test";
import { openSite, assertAccessible } from "dojo-web";

const site = await openSite();

async function ready(page) {
  await page.waitForFunction(() => customElements.get("star-rating") && document.querySelector("star-rating").shadowRoot);
  return page.getByRole("radiogroup", { name: "Overall rating" });
}
const stars = (page, property) =>
  page.$eval(
    "star-rating",
    (el, property) => [...el.shadowRoot.querySelectorAll('[role="radio"]')].map((r) => (property === "part" ? r.getAttribute("part") : getComputedStyle(r)[property])),
    property,
  );

test("the page is still accessible", async () => {
  const page = await site.open("/index.html");
  await ready(page);
  await page.$eval("star-rating", (el) => {
    el.value = 3;
  });
  await assertAccessible(page);
});

test("every star is a part, and the ones up to the value are filled", async () => {
  const page = await site.open("/index.html");
  await ready(page);
  assert.deepEqual(await stars(page, "part"), Array(5).fill("star"));
  await page.$eval("star-rating", (el) => {
    el.value = 3;
  });
  assert.deepEqual(await stars(page, "part"), ["star filled", "star filled", "star filled", "star", "star"]);
});

test("the page can style the stars through ::part", async () => {
  const page = await site.open("/index.html");
  await ready(page);
  await page.addStyleTag({ content: "star-rating::part(filled) { text-decoration: underline; } star-rating::part(star) { padding: 3px; }" });
  await page.$eval("star-rating", (el) => {
    el.value = 2;
  });
  const decorations = await stars(page, "textDecorationLine");
  assert.deepEqual(decorations, ["underline", "underline", "none", "none", "none"]);
  assert.deepEqual(await stars(page, "paddingTop"), Array(5).fill("3px"));
});

test("custom properties set the colours and the size", async () => {
  const page = await site.open("/index.html");
  await ready(page);
  const defaults = await stars(page, "fontSize");
  assert.deepEqual(defaults, Array(5).fill("24px"), "1.5rem by default");
  await page.$eval("star-rating", (el) => {
    el.style.setProperty("--star-color", "rgb(0, 128, 0)");
    el.style.setProperty("--star-empty-color", "rgb(1, 2, 3)");
    el.style.setProperty("--star-size", "2rem");
    el.value = 4;
  });
  assert.deepEqual(await stars(page, "color"), [...Array(4).fill("rgb(0, 128, 0)"), "rgb(1, 2, 3)"]);
  assert.deepEqual(await stars(page, "fontSize"), Array(5).fill("32px"));
});

test("the default colours are #b35c00 and #767676", async () => {
  const page = await site.open("/index.html");
  await ready(page);
  await page.$eval("star-rating", (el) => {
    el.value = 1;
  });
  const colors = await stars(page, "color");
  assert.deepEqual(colors.slice(0, 2), ["rgb(179, 92, 0)", "rgb(118, 118, 118)"]);
});

test("custom states tell the page's CSS whether it is rated or disabled", async () => {
  const page = await site.open("/index.html");
  await ready(page);
  const states = () =>
    page.evaluate(() => [!!document.querySelector("star-rating:state(rated)"), !!document.querySelector("star-rating:state(disabled)")]);
  assert.deepEqual(await states(), [false, false]);
  await page.getByRole("radio", { name: "2 stars" }).click();
  assert.deepEqual(await states(), [true, false]);
  await page.$eval("star-rating", (el) => el.setAttribute("disabled", ""));
  assert.deepEqual(await states(), [true, true]);
  await page.getByRole("button", { name: "Start over" }).click();
  await page.$eval("star-rating", (el) => el.removeAttribute("disabled"));
  assert.deepEqual(await states(), [false, false]);
});

test("a focused star shows a visible outline", async () => {
  const page = await site.open("/index.html");
  await ready(page);
  await page.getByLabel("Your name").focus();
  await page.keyboard.press("Tab");
  await page.keyboard.press("ArrowRight");
  const outline = await page.$eval("star-rating", (el) => {
    const style = getComputedStyle(el.shadowRoot.activeElement);
    return [style.outlineStyle, style.outlineWidth];
  });
  assert.deepEqual(outline, ["solid", "2px"]);
});

test("in forced colours the filled stars use the Highlight system colour", async () => {
  const page = await site.open("/index.html");
  await ready(page);
  await page.emulateMedia({ forcedColors: "active" });
  await page.$eval("star-rating", (el) => {
    el.value = 2;
  });
  const [filled, empty] = await page.$eval("star-rating", (el) => {
    const [a, , c] = el.shadowRoot.querySelectorAll('[role="radio"]');
    const probe = document.createElement("span");
    probe.style.color = "Highlight";
    document.body.append(probe);
    const highlight = getComputedStyle(probe).color;
    probe.remove();
    return [getComputedStyle(a).color === highlight, getComputedStyle(c).color === highlight];
  });
  assert.equal(filled, true);
  assert.equal(empty, false);
});
