import assert from "node:assert/strict";
import { test } from "node:test";
import { openSite, assertAccessible, assertNoPageErrors, assertValidHtml } from "dojo-web";

const site = await openSite();
const PEOPLE = ["Ana", "Bruno", "Carla"];

async function add(page, description, amount, paidBy = "Ana", split = PEOPLE) {
  await page.getByLabel("Description").fill(description);
  await page.getByLabel("Amount (€)").fill(String(amount));
  await page.getByLabel("Paid by").selectOption(paidBy);
  for (const person of PEOPLE) {
    await page.getByRole("checkbox", { name: person }).setChecked(split.includes(person));
  }
  await page.getByRole("button", { name: "Add expense" }).click();
}

const descriptions = (page) => page.$$eval("#expenses tr", (all) => all.map((tr) => tr.cells[0].textContent.trim()));
const status = async (page) => (await page.locator("#undo").textContent()).trim();
const focused = (page) => page.evaluate(() => document.activeElement.textContent.trim() || document.activeElement.id);

async function threeExpenses(page) {
  await add(page, "Dinner", 45, "Bruno");
  await add(page, "Taxi", 12, "Ana");
  await add(page, "Museum", 30, "Carla");
}

test("the page is still valid and accessible with an undo offer", async () => {
  await assertValidHtml("index.html");
  const page = await site.open("/index.html");
  await threeExpenses(page);
  await page.getByRole("button", { name: "Delete Taxi" }).click();
  await assertAccessible(page);
});

test("deleting offers an undo in a status region and focuses it", async () => {
  const page = await site.open("/index.html");
  await threeExpenses(page);
  await page.getByRole("button", { name: "Delete Taxi" }).click();
  assert.equal(await page.locator("#undo").getAttribute("role"), "status");
  assert.equal(await status(page), "Deleted Taxi. Undo");
  assert.equal(await focused(page), "Undo");
});

test("undo puts the expense back where it was, with its balances", async () => {
  const page = await site.open("/index.html");
  await threeExpenses(page);
  const before = await page.locator("#balances").textContent();
  await page.getByRole("button", { name: "Delete Taxi" }).click();
  await page.getByRole("button", { name: "Undo" }).click();
  assert.deepEqual(await descriptions(page), ["Dinner", "Taxi", "Museum"]);
  assert.equal(await page.locator("#balances").textContent(), before);
  assert.equal((await page.locator("#total").textContent()).trim(), "€87.00");
  assert.equal(await status(page), "");
  assert.equal(await page.evaluate(() => document.activeElement.getAttribute("aria-label")), "Delete Taxi");
  assertNoPageErrors(page);
});

test("only the last deletion can be undone", async () => {
  const page = await site.open("/index.html");
  await threeExpenses(page);
  await page.getByRole("button", { name: "Delete Dinner" }).click();
  await page.getByRole("button", { name: "Delete Museum" }).click();
  assert.equal(await status(page), "Deleted Museum. Undo");
  await page.getByRole("button", { name: "Undo" }).click();
  assert.deepEqual(await descriptions(page), ["Taxi", "Museum"]);
});

test("the offer goes away after five seconds and focus returns to the form", async () => {
  const page = await site.open("/index.html", { clock: true });
  await threeExpenses(page);
  await page.getByRole("button", { name: "Delete Taxi" }).click();
  await page.clock.runFor(4900);
  assert.equal(await status(page), "Deleted Taxi. Undo");
  await page.clock.runFor(200);
  assert.equal(await status(page), "");
  assert.equal(await page.evaluate(() => document.activeElement.id), "description");
  assert.deepEqual(await descriptions(page), ["Dinner", "Museum"]);
});

test("each deletion gets its own five seconds", async () => {
  const page = await site.open("/index.html", { clock: true });
  await threeExpenses(page);
  await page.getByRole("button", { name: "Delete Taxi" }).click();
  await page.clock.runFor(4000);
  await page.getByRole("button", { name: "Delete Dinner" }).click();
  await page.clock.runFor(4000);
  assert.equal(await status(page), "Deleted Dinner. Undo");
  await page.clock.runFor(1500);
  assert.equal(await status(page), "");
});

test("adding an expense withdraws the offer", async () => {
  const page = await site.open("/index.html");
  await threeExpenses(page);
  await page.getByRole("button", { name: "Delete Taxi" }).click();
  await add(page, "Coffee", 3);
  assert.equal(await status(page), "");
  assert.deepEqual(await descriptions(page), ["Dinner", "Museum", "Coffee"]);
});
