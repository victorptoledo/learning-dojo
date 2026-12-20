import assert from "node:assert/strict";
import { test } from "node:test";
import { openSite, assertAccessible, assertNoPageErrors, assertValidHtml } from "dojo-web";

const THANKS = "<!doctype html><html lang=en><title>Thanks</title><p>Thanks!</p></html>";
const site = await openSite({ routes: { "POST /api/feedback": () => ({ body: THANKS, headers: { "content-type": "text/html" } }) } });

async function ready(page) {
  await page.waitForFunction(() => customElements.get("star-rating") && document.querySelector("star-rating").shadowRoot);
  return page.getByRole("radiogroup", { name: "Overall rating" });
}
const posted = () => site.requests.filter((r) => r.method === "POST" && r.path === "/api/feedback");
const lastForm = () => new URLSearchParams(posted().at(-1).body);

test("the page is still valid and accessible", async () => {
  await assertValidHtml("index.html");
  const page = await site.open("/index.html");
  await ready(page);
  await assertAccessible(page);
});

test("the element is form-associated", async () => {
  const page = await site.open("/index.html");
  await ready(page);
  const facts = await page.$eval("star-rating", (el) => ({
    formAssociated: el.constructor.formAssociated,
    form: el.form?.id,
    name: el.name,
    willValidate: el.willValidate,
    inElements: [...document.forms.feedback.elements].includes(el),
  }));
  assert.deepEqual(facts, { formAssociated: true, form: "feedback", name: "score", willValidate: true, inElements: true });
});

test("required without a rating is invalid, with a message", async () => {
  const page = await site.open("/index.html");
  const group = await ready(page);
  const state = () =>
    page.$eval("star-rating", (el) => [el.validity.valueMissing, el.validationMessage, el.checkValidity(), document.forms.feedback.checkValidity()]);
  assert.deepEqual(await state(), [true, "Choose a rating.", false, false]);
  await group.getByRole("radio", { name: "3 stars" }).click();
  assert.deepEqual(await state(), [false, "", true, true]);
});

test("an invalid form is not sent", async () => {
  const page = await site.open("/index.html");
  await ready(page);
  const before = posted().length;
  await page.getByLabel("Your name").fill("Ana");
  await page.getByRole("button", { name: "Send feedback" }).click();
  await page.waitForTimeout(200);
  assert.equal(posted().length, before);
});

test("the rating is sent with the form", async () => {
  const page = await site.open("/index.html");
  const group = await ready(page);
  await page.getByLabel("Your name").fill("Ana");
  await group.getByRole("radio", { name: "4 stars" }).click();
  await page.getByLabel("Comments").fill("Bright & warm");
  await Promise.all([page.waitForURL("**/api/feedback"), page.getByRole("button", { name: "Send feedback" }).click()]);
  const form = lastForm();
  assert.deepEqual(form.getAll("score"), ["4"]);
  assert.equal(form.get("name"), "Ana");
  assert.equal(form.get("comments"), "Bright & warm");
});

test("without required, no rating sends no score", async () => {
  const page = await site.open("/index.html");
  await ready(page);
  await page.$eval("star-rating", (el) => el.removeAttribute("required"));
  assert.equal(await page.$eval("star-rating", (el) => el.validity.valid), true);
  await Promise.all([page.waitForURL("**/api/feedback"), page.getByRole("button", { name: "Send feedback" }).click()]);
  assert.equal(lastForm().has("score"), false);
});

test("reset goes back to the starting value", async () => {
  const page = await site.open("/index.html");
  const group = await ready(page);
  await group.getByRole("radio", { name: "5 stars" }).click();
  await page.getByRole("button", { name: "Start over" }).click();
  assert.equal(await page.$eval("star-rating", (el) => el.value), 0);
  assert.equal(await group.getByRole("radio", { checked: true }).count(), 0);
});

test("a disabled element cannot change and leaves the tab order", async () => {
  const page = await site.open("/index.html");
  const group = await ready(page);
  await page.$eval("star-rating", (el) => {
    el.value = 2;
    el.setAttribute("disabled", "");
  });
  await group.getByRole("radio", { name: "5 stars" }).click({ force: true });
  assert.equal(await page.$eval("star-rating", (el) => el.value), 2);
  const stars = await page.$eval("star-rating", (el) =>
    [...el.shadowRoot.querySelectorAll('[role="radio"]')].map((r) => [r.tabIndex, r.getAttribute("aria-disabled")]),
  );
  assert.deepEqual(stars, Array(5).fill([-1, "true"]));
  await page.$eval("star-rating", (el) => el.removeAttribute("disabled"));
  await group.getByRole("radio", { name: "5 stars" }).click();
  assert.equal(await page.$eval("star-rating", (el) => el.value), 5);
  assertNoPageErrors(page);
});
