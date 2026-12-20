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

const items = (page, selector) => page.$$eval(`${selector} li`, (all) => all.map((li) => li.textContent.trim()));

test("the page is still valid and accessible", async () => {
  await assertValidHtml("index.html");
  const page = await site.open("/index.html");
  await add(page, "Dinner", 45, "Bruno");
  await assertAccessible(page);
});

test("with no expenses everybody is settled", async () => {
  const page = await site.open("/index.html");
  assert.deepEqual(await items(page, "#balances"), ["Ana is settled", "Bruno is settled", "Carla is settled"]);
  assert.deepEqual(await items(page, "#transfers"), ["Nobody owes anything."]);
});

test("one expense shared by three", async () => {
  const page = await site.open("/index.html");
  await add(page, "Dinner", 45, "Bruno");
  assert.deepEqual(await items(page, "#balances"), ["Ana owes €15.00", "Bruno is owed €30.00", "Carla owes €15.00"]);
  assert.deepEqual(await items(page, "#transfers"), ["Ana pays Bruno €15.00", "Carla pays Bruno €15.00"]);
});

test("leftover cents go to the first people of the split", async () => {
  const page = await site.open("/index.html");
  await add(page, "Water", 10, "Carla");
  assert.deepEqual(await items(page, "#balances"), ["Ana owes €3.34", "Bruno owes €3.33", "Carla is owed €6.67"]);
  await add(page, "Bread", 0.05, "Carla", ["Bruno", "Carla"]);
  assert.deepEqual(await items(page, "#balances"), ["Ana owes €3.34", "Bruno owes €3.36", "Carla is owed €6.70"]);
});

test("the fewest transfers, largest debts first", async () => {
  const page = await site.open("/index.html");
  await add(page, "Apartment", 90, "Ana");
  await add(page, "Museum", 30, "Bruno", ["Carla"]);
  assert.deepEqual(await items(page, "#balances"), ["Ana is owed €60.00", "Bruno is settled", "Carla owes €60.00"]);
  assert.deepEqual(await items(page, "#transfers"), ["Carla pays Ana €60.00"]);
  await add(page, "Fado", 40, "Carla", ["Ana", "Bruno"]);
  assert.deepEqual(await items(page, "#balances"), ["Ana is owed €40.00", "Bruno owes €20.00", "Carla owes €20.00"]);
  assert.deepEqual(await items(page, "#transfers"), ["Bruno pays Ana €20.00", "Carla pays Ana €20.00"]);
});

test("every row has a delete button named after its expense", async () => {
  const page = await site.open("/index.html");
  await add(page, "Dinner", 45, "Bruno");
  await add(page, "Taxi", 12, "Ana");
  assert.equal(await page.getByRole("button", { name: "Delete Dinner" }).count(), 1);
  assert.equal(await page.getByRole("button", { name: "Delete Taxi" }).count(), 1);
});

test("deleting a row updates the table, the total and the balances", async () => {
  const page = await site.open("/index.html");
  await add(page, "Dinner", 45, "Bruno");
  await add(page, "Taxi", 12, "Ana");
  await add(page, "Dinner", 9, "Carla");
  await page.getByRole("button", { name: "Delete Dinner" }).first().click();
  const descriptions = await page.$$eval("#expenses tr", (all) => all.map((tr) => tr.cells[0].textContent.trim()));
  assert.deepEqual(descriptions, ["Taxi", "Dinner"]);
  assert.equal((await page.locator("#total").textContent()).trim(), "€21.00");
  assert.deepEqual(await items(page, "#balances"), ["Ana is owed €5.00", "Bruno owes €7.00", "Carla is owed €2.00"]);
  assert.deepEqual(await items(page, "#transfers"), ["Bruno pays Ana €5.00", "Bruno pays Carla €2.00"]);
  assertNoPageErrors(page);
});

test("deleting the last expense settles everybody", async () => {
  const page = await site.open("/index.html");
  await add(page, "Dinner", 45, "Bruno");
  await page.getByRole("button", { name: "Delete Dinner" }).click();
  assert.equal(await page.locator("#expenses tr").count(), 0);
  assert.deepEqual(await items(page, "#transfers"), ["Nobody owes anything."]);
});
