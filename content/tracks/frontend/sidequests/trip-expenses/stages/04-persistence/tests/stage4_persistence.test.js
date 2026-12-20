import assert from "node:assert/strict";
import { test } from "node:test";
import { openSite, assertAccessible, assertNoPageErrors, assertValidHtml, settle } from "dojo-web";

const RATES = { EUR: 1, USD: 1.08, GBP: 0.84 };
const site = await openSite({ routes: { "GET /api/rates": () => ({ json: RATES }) } });
const slow = await openSite({ routes: { "GET /api/rates": () => ({ json: RATES, delayMs: 800 }) } });
const broken = await openSite({ routes: { "GET /api/rates": () => ({ status: 503, json: { error: "down" } }) } });
const PEOPLE = ["Ana", "Bruno", "Carla"];
const SAVED = JSON.stringify([
  { description: "Dinner", cents: 4500, paidBy: "Bruno", split: PEOPLE },
  { description: "Taxi", cents: 1250, paidBy: "Ana", split: ["Ana", "Carla"] },
]);

async function add(page, description, amount, paidBy = "Ana", split = PEOPLE) {
  await page.getByLabel("Description").fill(description);
  await page.getByLabel("Amount (€)").fill(String(amount));
  await page.getByLabel("Paid by").selectOption(paidBy);
  for (const person of PEOPLE) {
    await page.getByRole("checkbox", { name: person }).setChecked(split.includes(person));
  }
  await page.getByRole("button", { name: "Add expense" }).click();
}

const amounts = (page) => page.$$eval("#expenses tr", (all) => all.map((tr) => tr.cells[3].textContent.trim()));
const text = async (page, selector) => (await page.locator(selector).textContent()).trim();
const items = (page, selector) => page.$$eval(`${selector} li`, (all) => all.map((li) => li.textContent.trim()));

async function ready(page) {
  await page.waitForFunction(() => !document.querySelector("#currency").disabled);
}

test("the page is still valid and accessible", async () => {
  await assertValidHtml("index.html");
  const page = await site.open("/index.html");
  await ready(page);
  await assertAccessible(page);
});

test("expenses survive a reload", async () => {
  const page = await site.open("/index.html");
  await add(page, "Dinner", 45, "Bruno");
  await add(page, "Taxi", 12.5, "Ana", ["Ana", "Carla"]);
  await page.reload();
  const descriptions = await page.$$eval("#expenses tr", (all) => all.map((tr) => tr.cells[0].textContent.trim()));
  assert.deepEqual(descriptions, ["Dinner", "Taxi"]);
  assert.equal(await text(page, "#total"), "€57.50");
});

test("they are stored as JSON under trip-expenses", async () => {
  const page = await site.open("/index.html");
  await add(page, "Dinner", 45, "Bruno");
  await add(page, "Taxi", 12.5, "Ana", ["Ana", "Carla"]);
  const stored = await page.evaluate(() => JSON.parse(localStorage.getItem("trip-expenses")));
  assert.deepEqual(stored, JSON.parse(SAVED));
  await page.getByRole("button", { name: "Delete Dinner" }).click();
  const after = await page.evaluate(() => JSON.parse(localStorage.getItem("trip-expenses")));
  assert.deepEqual(after.map((e) => e.description), ["Taxi"]);
});

test("saved expenses are shown when the page opens", async () => {
  const page = await site.open("/index.html", { storage: { "trip-expenses": SAVED } });
  assert.deepEqual(await amounts(page), ["€45.00", "€12.50"]);
  assert.deepEqual(await items(page, "#balances"), ["Ana owes €8.75", "Bruno is owed €30.00", "Carla owes €21.25"]);
});

test("broken storage starts an empty trip without errors", async () => {
  const page = await site.open("/index.html", { storage: { "trip-expenses": "{not json" } });
  await settle(page);
  assert.equal(await page.locator("#expenses tr").count(), 0);
  assertNoPageErrors(page);
});

test("the currency is disabled until the rates arrive", async () => {
  const page = await slow.open("/index.html");
  assert.equal(await page.getByLabel("Show amounts in").isDisabled(), true);
  await ready(page);
  assert.equal(await page.getByLabel("Show amounts in").inputValue(), "EUR");
});

test("choosing a currency converts every amount and goes in the URL", async () => {
  const page = await site.open("/index.html", { storage: { "trip-expenses": SAVED } });
  await ready(page);
  await page.getByLabel("Show amounts in").selectOption("USD");
  assert.deepEqual(await amounts(page), ["US$48.60", "US$13.50"]);
  assert.equal(await text(page, "#total"), "US$62.10");
  assert.equal(new URL(page.url()).searchParams.get("currency"), "USD");
  await page.getByLabel("Show amounts in").selectOption("EUR");
  assert.equal(new URL(page.url()).searchParams.has("currency"), false);
  assert.deepEqual(await amounts(page), ["€45.00", "€12.50"]);
});

test("balances and transfers use the currency too", async () => {
  const page = await site.open("/index.html", { storage: { "trip-expenses": SAVED } });
  await ready(page);
  await page.getByLabel("Show amounts in").selectOption("GBP");
  assert.deepEqual(await items(page, "#balances"), ["Ana owes £7.35", "Bruno is owed £25.20", "Carla owes £17.85"]);
  assert.deepEqual(await items(page, "#transfers"), ["Carla pays Bruno £17.85", "Ana pays Bruno £7.35"]);
});

test("the currency in the URL is chosen when the page opens", async () => {
  const page = await site.open("/index.html?currency=GBP", { storage: { "trip-expenses": SAVED } });
  await ready(page);
  await page.waitForFunction(() => document.querySelector("#total").textContent.includes("£"));
  assert.equal(await page.getByLabel("Show amounts in").inputValue(), "GBP");
  assert.deepEqual(await amounts(page), ["£37.80", "£10.50"]);
});

test("an unknown currency in the URL is ignored", async () => {
  const page = await site.open("/index.html?currency=XYZ", { storage: { "trip-expenses": SAVED } });
  await ready(page);
  assert.equal(await page.getByLabel("Show amounts in").inputValue(), "EUR");
  assert.deepEqual(await amounts(page), ["€45.00", "€12.50"]);
});

test("new expenses are entered in euros whatever the display", async () => {
  const page = await site.open("/index.html");
  await ready(page);
  await page.getByLabel("Show amounts in").selectOption("USD");
  await add(page, "Tram", 10);
  assert.deepEqual(await amounts(page), ["US$10.80"]);
  const stored = await page.evaluate(() => JSON.parse(localStorage.getItem("trip-expenses")));
  assert.equal(stored[0].cents, 1000);
});

test("without rates the page says so and stays in euros", async () => {
  const page = await broken.open("/index.html", { storage: { "trip-expenses": SAVED } });
  await page.waitForFunction(() => document.querySelector("[role=alert]")?.textContent.trim());
  assert.equal(await page.getByRole("alert").textContent().then((t) => t.trim()), "Exchange rates are unavailable, so amounts are shown in euros.");
  assert.equal(await page.getByLabel("Show amounts in").isDisabled(), true);
  assert.deepEqual(await amounts(page), ["€45.00", "€12.50"]);
  assertNoPageErrors(page);
});

test("an undone deletion is saved too", async () => {
  const page = await site.open("/index.html", { storage: { "trip-expenses": SAVED } });
  await page.getByRole("button", { name: "Delete Dinner" }).click();
  await page.getByRole("button", { name: "Undo" }).click();
  await page.reload();
  const descriptions = await page.$$eval("#expenses tr", (all) => all.map((tr) => tr.cells[0].textContent.trim()));
  assert.deepEqual(descriptions, ["Dinner", "Taxi"]);
});
