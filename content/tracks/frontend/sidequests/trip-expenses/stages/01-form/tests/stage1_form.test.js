import assert from "node:assert/strict";
import { test } from "node:test";
import { openSite, assertAccessible, assertNoPageErrors, assertValidHtml } from "dojo-web";

const site = await openSite();
const PEOPLE = ["Ana", "Bruno", "Carla"];

async function fill(page, { description = "", amount = "", paidBy = "Ana", split = PEOPLE } = {}) {
  await page.getByLabel("Description").fill(description);
  await page.getByLabel("Amount (€)").fill(String(amount));
  await page.getByLabel("Paid by").selectOption(paidBy);
  for (const person of PEOPLE) {
    await page.getByRole("checkbox", { name: person }).setChecked(split.includes(person));
  }
  await page.getByRole("button", { name: "Add expense" }).click();
}

const rows = (page) =>
  page.$$eval("#expenses tr", (all) => all.map((tr) => [...tr.cells].slice(0, 4).map((td) => td.textContent.trim())));

async function errorOf(page, label) {
  const field = page.getByLabel(label);
  const id = await field.getAttribute("aria-describedby");
  assert.ok(id, `${label} needs aria-describedby pointing at its error`);
  return (await page.locator(`#${id}`).textContent()).trim();
}

test("the HTML is valid and the page is accessible", async () => {
  await assertValidHtml("index.html");
  const page = await site.open("/index.html");
  await assertAccessible(page);
});

test("an empty form shows the description error and focuses it", async () => {
  const page = await site.open("/index.html");
  await fill(page, { description: "", amount: "" });
  assert.equal(await errorOf(page, "Description"), "Enter a description.");
  assert.equal(await page.getByLabel("Description").getAttribute("aria-invalid"), "true");
  assert.equal(await errorOf(page, "Amount (€)"), "Enter an amount.");
  assert.equal(await page.evaluate(() => document.activeElement.id), "description");
  assert.deepEqual(await rows(page), []);
  assertNoPageErrors(page);
});

test("a description of spaces is missing too", async () => {
  const page = await site.open("/index.html");
  await fill(page, { description: "   ", amount: "10" });
  assert.equal(await errorOf(page, "Description"), "Enter a description.");
  assert.deepEqual(await rows(page), []);
});

for (const [amount, text] of [
  ["0", "The amount must be at least €0.01."],
  ["-5", "The amount must be at least €0.01."],
  ["1.234", "Use at most two decimals."],
]) {
  test(`the amount ${amount} is refused and focused`, async () => {
    const page = await site.open("/index.html");
    await fill(page, { description: "Taxi", amount });
    assert.equal(await errorOf(page, "Amount (€)"), text);
    assert.equal(await page.getByLabel("Amount (€)").getAttribute("aria-invalid"), "true");
    assert.equal(await page.evaluate(() => document.activeElement.id), "amount");
    assert.notEqual(await page.getByLabel("Description").getAttribute("aria-invalid"), "true");
  });
}

test("someone must share the expense", async () => {
  const page = await site.open("/index.html");
  await fill(page, { description: "Taxi", amount: "12", split: [] });
  assert.equal((await page.locator("#split-error").textContent()).trim(), "Choose at least one person.");
  assert.equal(await page.evaluate(() => document.activeElement.value), "Ana", "focus the first checkbox");
  assert.deepEqual(await rows(page), []);
});

test("a valid expense becomes a row and the form starts over", async () => {
  const page = await site.open("/index.html");
  await fill(page, { description: "  Dinner at Ramiro ", amount: "45", paidBy: "Bruno", split: ["Ana", "Carla"] });
  assert.deepEqual(await rows(page), [["Dinner at Ramiro", "Bruno", "Ana, Carla", "€45.00"]]);
  assert.equal((await page.locator("#total").textContent()).trim(), "€45.00");
  assert.equal(await page.getByLabel("Description").inputValue(), "");
  assert.equal(await page.getByLabel("Paid by").inputValue(), "Ana");
  for (const person of PEOPLE) {
    assert.equal(await page.getByRole("checkbox", { name: person }).isChecked(), true);
  }
  assert.equal(await page.evaluate(() => document.activeElement.id), "description");
});

test("fixing a field clears its error", async () => {
  const page = await site.open("/index.html");
  await fill(page, { description: "", amount: "3" });
  await fill(page, { description: "Coffee", amount: "3.20" });
  assert.equal(await errorOf(page, "Description"), "");
  assert.notEqual(await page.getByLabel("Description").getAttribute("aria-invalid"), "true");
  assert.deepEqual(await rows(page), [["Coffee", "Ana", "Ana, Bruno, Carla", "€3.20"]]);
});

test("the total adds up every expense", async () => {
  const page = await site.open("/index.html");
  await fill(page, { description: "Dinner", amount: "45" });
  await fill(page, { description: "Tram tickets", amount: "12.35", paidBy: "Carla" });
  await fill(page, { description: "Pastéis", amount: "0.1" });
  assert.equal((await rows(page)).length, 3);
  assert.equal((await page.locator("#total").textContent()).trim(), "€57.45");
  assertNoPageErrors(page);
});
