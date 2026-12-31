import assert from "node:assert/strict";
import { test } from "node:test";
import { assertAccessible, assertNoPageErrors, assertValidHtml, computed, openSite } from "dojo-web";

const site = await openSite();
const look = async (page) => ({
  lit: await page.locator("#room").evaluate((room) => room.classList.contains("lit")),
  state: await page.locator("#state").textContent(),
  button: await page.locator("#switch").textContent(),
  color: (await computed(page, "#room", ["background-color"]))["background-color"],
});
const OFF = { lit: false, state: "The lamp is off.", button: "Turn on", color: "rgb(38, 38, 38)" };
const ON = { lit: true, state: "The lamp is on.", button: "Turn off", color: "rgb(255, 243, 176)" };

test("the page is valid HTML with a button", async () => {
  await assertValidHtml("index.html");
  const page = await site.open();
  assert.equal(await page.getByRole("button", { name: "Turn on" }).count(), 1);
});

test("it starts off, one click turns it on, the next turns it off", async () => {
  const page = await site.open();
  assert.deepEqual(await look(page), OFF);
  await page.locator("#switch").click();
  assert.deepEqual(await look(page), ON);
  await page.locator("#switch").click();
  assert.deepEqual(await look(page), OFF);
  assertNoPageErrors(page);
});

test("the keyboard works too", async () => {
  const page = await site.open();
  await page.keyboard.press("Tab");
  await page.keyboard.press("Enter");
  assert.deepEqual(await look(page), ON);
});

test("the text is readable in both states", async () => {
  const page = await site.open();
  await assertAccessible(page);
  await page.locator("#switch").click();
  await assertAccessible(page);
});

test("the colors come from the CSS, not from JavaScript", async () => {
  const page = await site.open();
  await page.locator("#switch").click();
  assert.equal(await page.locator("#room").getAttribute("style"), null);
});
