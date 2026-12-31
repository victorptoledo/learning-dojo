import assert from "node:assert/strict";
import { test } from "node:test";
import { assertAccessible, assertNoPageErrors, openSite } from "dojo-web";

const site = await openSite();
const tags = (page) => page.locator("#tags li").evaluateAll((all) => all.map((one) => one.dataset.tag));
const value = (page) => page.getByLabel("Add a tag").inputValue();

/** Types with real key presses; "\n" is Enter. */
async function type(page, text) {
  await page.getByLabel("Add a tag").focus();
  for (const key of text) await page.keyboard.press(key === "\n" ? "Enter" : key === " " ? "Space" : key);
}

test("cleanTag()", async () => {
  const page = await site.open();
  const out = await page.evaluate(async () => {
    const { cleanTag } = await import("/app.js");
    return ["  Black   Cat ", "SEA", "   ", "new\tyork city"].map(cleanTag);
  });
  assert.deepEqual(out, ["black-cat", "sea", "", "new-york-city"]);
});

test("Enter adds, empties the field and does not send the form", async () => {
  const page = await site.open();
  await type(page, "Red Boat\nsea\n");
  assert.deepEqual(await tags(page), ["red-boat", "sea"]);
  assert.equal(await value(page), "");
  assert.match(page.url(), /index\.html$/, "the form was sent");
  assertNoPageErrors(page);
});

test("a comma adds too, and does not stay", async () => {
  const page = await site.open();
  await type(page, "cat,dog,bi");
  assert.deepEqual(await tags(page), ["cat", "dog"]);
  assert.equal(await value(page), "bi");
});

test("blank and repeated tags are not added", async () => {
  const page = await site.open();
  await type(page, "cat\nCAT\n  \n,");
  assert.deepEqual(await tags(page), ["cat"]);
  assert.equal(await value(page), "");
});

test("Backspace removes the last tag only when the field is empty", async () => {
  const page = await site.open();
  await type(page, "cat\ndog\nab");
  await page.keyboard.press("Backspace");
  assert.deepEqual([await tags(page), await value(page)], [["cat", "dog"], "a"]);
  await page.keyboard.press("Backspace");
  assert.deepEqual([await tags(page), await value(page)], [["cat", "dog"], ""]);
  await page.keyboard.press("Backspace");
  assert.deepEqual(await tags(page), ["cat"]);
  await page.keyboard.press("Backspace");
  await page.keyboard.press("Backspace");
  assert.deepEqual(await tags(page), []);
  assertNoPageErrors(page);
});

test("the button removes its own tag and gives the focus back", async () => {
  const page = await site.open();
  await type(page, "cat\ndog\neel\n");
  await page.getByRole("button", { name: "Remove dog" }).click();
  assert.deepEqual(await tags(page), ["cat", "eel"]);
  assert.equal(await page.evaluate(() => document.activeElement.id), "tag");
});

test("a tag is text, never HTML", async () => {
  const page = await site.open();
  await page.getByLabel("Add a tag").fill('<img/src=x>');
  await page.keyboard.press("Enter");
  assert.equal(await page.locator("#tags img").count(), 0);
  assert.equal(await page.locator("#tags li").textContent(), "<img/src=x> ×");
  await assertAccessible(page);
});

test("Enter that picks a word while composing is ignored", async () => {
  const page = await site.open();
  await page.getByLabel("Add a tag").fill("ねこ");
  const press = (isComposing) =>
    page.evaluate((composing) => {
      const event = new KeyboardEvent("keydown", { key: "Enter", isComposing: composing, bubbles: true, cancelable: true });
      document.querySelector("#tag").dispatchEvent(event);
    }, isComposing);
  await press(true);
  assert.deepEqual(await tags(page), []);
  await press(false);
  assert.deepEqual(await tags(page), ["ねこ"]);
});
