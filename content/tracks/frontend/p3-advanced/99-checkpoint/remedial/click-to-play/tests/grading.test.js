import assert from "node:assert/strict";
import { test } from "node:test";
import { assertAccessible, assertNoPageErrors, openSite, settle } from "dojo-web";

const site = await openSite();
const played = () => site.requests.filter((one) => one.path === "/player.html").map((one) => one.query.v);
const boxes = (page) => page.locator(".video").evaluateAll((all) => all.map((one) => {
  const { y, width, height } = one.getBoundingClientRect();
  return [y, width, height].map(Math.round);
}));

async function open(options) {
  site.requests.length = 0;
  return site.open("/index.html", options);
}

test("nothing of the player is loaded before a click, and then only that video", async () => {
  const page = await open();
  assert.deepEqual(played(), []);
  await page.locator(".play").first().click();
  await settle(page, 150);
  assert.deepEqual(played(), ["knots-1"]);
  assert.equal(await page.locator(".play").count(), 1, "the other button stays");
});

test("the iframe has a name, a sandbox and the whole id", async () => {
  const page = await open();
  await page.locator(".play").nth(1).click();
  const frame = page.locator("iframe");
  assert.equal(await frame.getAttribute("title"), "Fish & chips");
  assert.equal(await frame.getAttribute("sandbox"), "allow-scripts");
  assert.equal(await frame.getAttribute("allow"), "autoplay; fullscreen");
  await settle(page, 150);
  assert.deepEqual(played(), ["a&b c"]);
});

test("the keyboard works and the focus moves to the player", async () => {
  const page = await open();
  await page.getByRole("button", { name: "Play: Tie a knot" }).focus();
  await page.keyboard.press("Enter");
  assert.equal(await page.evaluate(() => document.activeElement.tagName), "IFRAME");
  await assertAccessible(page);
});

test("16 / 9 before and after the click, at any width", async () => {
  for (const [width, column] of [[1280, 640], [320, 320]]) {
    const page = await open({ width });
    const before = await boxes(page);
    assert.deepEqual(before[0].slice(1), [column, Math.round((column * 9) / 16)], `at ${width}px`);
    const image = await page.locator(".play img").first().boundingBox();
    assert.deepEqual([image.width, image.height].map(Math.round), before[0].slice(1), "the picture fills the space");
    await page.locator(".play").first().click();
    assert.deepEqual(await boxes(page), before, "the page moved");
    const frame = await page.locator("iframe").boundingBox();
    assert.deepEqual([frame.width, frame.height].map(Math.round), before[0].slice(1), "the player fills the space");
  }
});

test("the policy is there, and the page works under it", async () => {
  const response = await fetch(site.url("/index.html"));
  const policy = Object.fromEntries((response.headers.get("content-security-policy") ?? "").split(";").map((part) => {
    const [name, ...values] = part.trim().split(/\s+/);
    return [name, values.join(" ")];
  }));
  assert.equal(policy["default-src"], "'self'");
  assert.equal(policy["frame-src"], "'self'");
  assert.equal(policy["object-src"], "'none'");
  assert.equal(policy["base-uri"], "'none'");
  assert.equal(policy["frame-ancestors"], "'self'");
  assert.doesNotMatch(policy["script-src"] ?? "", /unsafe/);
  assert.equal(response.headers.get("x-content-type-options"), "nosniff");
  const page = await open();
  await page.locator(".play").first().click();
  await settle(page, 150);
  assert.equal(await page.frameLocator("iframe").locator("p").textContent(), "The player.");
  assert.deepEqual(page.dojoConsole.filter((line) => /content security/i.test(line)), []);
  assertNoPageErrors(page);
});
