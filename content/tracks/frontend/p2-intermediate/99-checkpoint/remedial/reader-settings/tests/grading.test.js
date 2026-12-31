import assert from "node:assert/strict";
import { test } from "node:test";
import { assertNoPageErrors, openSite } from "dojo-web";

let down = false;
const site = await openSite({
  routes: {
    "GET /api/settings": () => ({ json: { name: "Ada", digest: "daily", sounds: true } }),
    "PATCH /api/settings": () => (down ? { status: 503, json: {} } : { json: {} }),
  },
});
const sent = () => site.requests.filter((one) => one.method === "PATCH").map((one) => JSON.parse(String(one.body)));
const theme = (page) => page.evaluate(() => [document.documentElement.dataset.theme, document.querySelector("#dark").checked, localStorage.getItem("theme")]);

async function open(options) {
  down = false;
  site.requests.length = 0;
  const page = await site.open("/index.html", options);
  await page.waitForFunction(() => document.querySelector("#name").value === "Ada");
  return page;
}
const says = (page, text) => page.locator("#status", { hasText: text }).waitFor();

test("the account's values are in the form", async () => {
  const page = await open();
  const out = await page.evaluate(async () => {
    const { readForm } = await import("/app.js");
    return readForm(document.querySelector("#settings"));
  });
  assert.deepEqual(out, { name: "Ada", digest: "daily", sounds: true });
  assert.equal(await page.locator("#save").isDisabled(), true);
  assertNoPageErrors(page);
});

test("Save follows the form, there and back", async () => {
  const page = await open();
  await page.getByLabel("Sounds").uncheck();
  assert.equal(await page.locator("#save").isEnabled(), true);
  await page.getByLabel("Sounds").check();
  assert.equal(await page.locator("#save").isDisabled(), true);
  await page.getByLabel("Name").fill("  Ada ");
  assert.equal(await page.locator("#save").isDisabled(), true, "spaces around the name are not a change");
});

test("only the changes are sent, compared with the last save", async () => {
  const page = await open();
  await page.getByLabel("Sounds").uncheck();
  await page.getByLabel("Email digest").selectOption("weekly");
  await page.locator("#save").click();
  await says(page, "Saved.");
  assert.deepEqual(sent(), [{ digest: "weekly", sounds: false }]);
  assert.equal(await page.locator("#save").isDisabled(), true);
  await page.getByLabel("Name").fill("Grace");
  await page.keyboard.press("Enter");
  await page.waitForFunction(() => document.querySelector("#save").disabled);
  assert.deepEqual(sent()[1], { name: "Grace" });
  assert.match(site.requests.find((one) => one.method === "PATCH").headers["content-type"], /application\/json/);
});

test("a save that fails keeps the form and can be repeated", async () => {
  const page = await open();
  down = true;
  await page.getByLabel("Name").fill("Grace");
  await page.locator("#save").click();
  await says(page, "Not saved. Try again.");
  assert.equal(await page.getByLabel("Name").inputValue(), "Grace");
  assert.equal(await page.locator("#save").isEnabled(), true);
  down = false;
  await page.locator("#save").click();
  await says(page, "Saved.");
  assert.deepEqual(sent(), [{ name: "Grace" }, { name: "Grace" }]);
});

test("without a stored theme, the system decides", async () => {
  assert.deepEqual(await theme(await open({ colorScheme: "dark" })), ["dark", true, null]);
  assert.deepEqual(await theme(await open({ colorScheme: "light" })), ["light", false, null]);
});

test("the theme is remembered on this device only", async () => {
  const page = await open();
  await page.getByLabel("Dark theme").check();
  assert.deepEqual(await theme(page), ["dark", true, "dark"]);
  await page.reload();
  assert.deepEqual(await theme(page), ["dark", true, "dark"]);
  await page.getByLabel("Dark theme").uncheck();
  assert.deepEqual(await theme(page), ["light", false, "light"]);
  assert.deepEqual(sent(), []);
  assert.deepEqual(await theme(await open({ colorScheme: "dark", storage: { theme: "light" } })), ["light", false, "light"]);
});
