import assert from "node:assert/strict";
import { test } from "node:test";
import { openSite, assertAccessible, assertNoPageErrors } from "dojo-web";

const reviews = [
  { id: 1, author: "Marta", rating: 5, body: "", bodyHtml: "<p>Warm <em>light</em>, <strong>no</strong> flicker.</p><p>Second paragraph.</p>" },
  { id: 2, author: "Img", rating: 1, body: "", bodyHtml: '<p>Nice <img src=x onerror="window.pwned=1"> lamp</p>' },
  { id: 3, author: "Js link", rating: 2, body: "", bodyHtml: '<p><a href="javascript:window.pwned=2">click</a> me</p>' },
  { id: 4, author: "Attrs", rating: 3, body: "", bodyHtml: '<p onclick="window.pwned=3" class="big" style="color:red">Hi <strong>there</strong></p>' },
  { id: 5, author: "Script", rating: 4, body: "", bodyHtml: "<script>window.pwned=4</script><p>after</p><style>body{display:none}</style>" },
  { id: 6, author: "Link", rating: 5, body: "", bodyHtml: '<p>See <a href="https://example.com/lamp" target="_blank" onclick="x()">the lamp</a>.</p>' },
  { id: 7, author: "Wrapped", rating: 4, body: "", bodyHtml: '<div class="x"><span title="t">wrapped</span> text</div>' },
  { id: 8, author: "Svg", rating: 2, body: "", bodyHtml: '<svg><script>window.pwned=5</script><text>svg text</text></svg><p>plain</p>' },
  { id: 9, author: "Plain", rating: 3, body: "Only <b>plain</b> text" },
];
const site = await openSite({ routes: { "GET /api/reviews": () => ({ json: reviews }) } });

async function loaded(page) {
  await page.waitForFunction(() => document.querySelector("#reviews").getAttribute("aria-busy") === "false");
}
// Only the rows in view are in the DOM: scroll the feed to the review first.
async function bodyOf(page, author) {
  const index = reviews.findIndex((review) => review.author === author);
  await page.$eval("#reviews", (feed, top) => {
    feed.scrollTop = top;
  }, index * 120);
  const body = page.getByRole("article", { name: author, exact: true }).locator(".body");
  await body.waitFor({ state: "attached" });
  return body;
}
const html = async (page, author) => (await bodyOf(page, author)).evaluate((element) => element.innerHTML);

test("the page loads under the policy, without violations, and stays accessible", async () => {
  const page = await site.open("/index.html");
  await loaded(page);
  assert.equal(await page.locator('#reviews article[aria-posinset="1"]').getAttribute("aria-setsize"), "9");
  assert.deepEqual(page.dojoConsole, [], "no console errors, such as CSP or Trusted Types violations");
  await assertAccessible(page);
  assertNoPageErrors(page);
});

test("_headers sends a strict CSP that requires Trusted Types", async () => {
  const response = await fetch(site.url("/index.html"));
  const csp = response.headers.get("content-security-policy");
  assert.ok(csp, "a Content-Security-Policy header on /index.html");
  const directives = Object.fromEntries(
    csp.split(";").map((part) => part.trim().split(/\s+/)).filter(([name]) => name).map(([name, ...values]) => [name.toLowerCase(), values]),
  );
  for (const [name, values] of Object.entries({
    "default-src": ["'self'"],
    "script-src": ["'self'"],
    "object-src": ["'none'"],
    "base-uri": ["'none'"],
    "frame-ancestors": ["'none'"],
    "require-trusted-types-for": ["'script'"],
    "trusted-types": ["reviews"],
  })) {
    assert.deepEqual(directives[name], values, `${name} ${values.join(" ")}`);
  }
  assert.doesNotMatch(csp, /unsafe-inline|unsafe-eval|\*/, "no unsafe-inline, unsafe-eval or wildcard");
  assert.equal(response.headers.get("x-content-type-options"), "nosniff");
});

test("Trusted Types are enforced: a plain string cannot reach innerHTML", async () => {
  const page = await site.open("/index.html");
  await loaded(page);
  const outcome = await page.evaluate(() => {
    try {
      document.querySelector("h1").innerHTML = "<b>x</b>";
      return "allowed";
    } catch (error) {
      return error.name;
    }
  });
  assert.equal(outcome, "TypeError");
});

test("allowed markup is kept, without attributes", async () => {
  const page = await site.open("/index.html");
  await loaded(page);
  assert.equal(await html(page, "Marta"), "<p>Warm <em>light</em>, <strong>no</strong> flicker.</p><p>Second paragraph.</p>");
  assert.equal(await html(page, "Attrs"), "<p>Hi <strong>there</strong></p>");
});

test("images, scripts, styles and svg are removed and never run", async () => {
  const page = await site.open("/index.html");
  await loaded(page);
  assert.equal(await html(page, "Img"), "<p>Nice  lamp</p>");
  assert.equal(await html(page, "Script"), "<p>after</p>");
  assert.equal(await html(page, "Svg"), "<p>plain</p>");
  for (const review of reviews) {
    await bodyOf(page, review.author);
    assert.equal(await page.locator("#reviews img, #reviews script, #reviews style, #reviews svg").count(), 0);
  }
  await page.waitForTimeout(100);
  assert.equal(await page.evaluate(() => window.pwned), undefined);
  assert.notEqual(await page.locator("body").evaluate((b) => getComputedStyle(b).display), "none");
});

test("links keep only a safe href and get rel", async () => {
  const page = await site.open("/index.html");
  await loaded(page);
  assert.equal(
    await html(page, "Link"),
    '<p>See <a href="https://example.com/lamp" rel="nofollow ugc noopener noreferrer">the lamp</a>.</p>',
  );
  assert.equal(await html(page, "Js link"), "<p>click me</p>");
});

test("unknown elements keep their text", async () => {
  const page = await site.open("/index.html");
  await loaded(page);
  assert.equal(await html(page, "Wrapped"), "wrapped text");
});

test("a review without bodyHtml still shows its text as text", async () => {
  const page = await site.open("/index.html");
  await loaded(page);
  assert.equal(await (await bodyOf(page, "Plain")).textContent(), "Only <b>plain</b> text");
});
