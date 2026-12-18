import assert from "node:assert/strict";
import { test } from "node:test";
import { openSite, assertNoPageErrors } from "dojo-web";

// /inject.js?code=... serves code from the page's own origin, as the app's scripts would be.
const site = await openSite({
  routes: {
    "POST /api/errors": () => ({ status: 204 }),
    "GET /inject.js": (request) => ({ body: request.query.code, headers: { "content-type": "text/javascript" } }),
  },
});
const inject = (page, code) => page.addScriptTag({ url: `/inject.js?code=${encodeURIComponent(code)}&n=${Math.random()}` });

const reports = (since) =>
  site.requests.slice(since).filter((r) => r.method === "POST" && r.path === "/api/errors").map((r) => JSON.parse(r.body));

async function waitForReports(since, count, ms = 2000) {
  const end = Date.now() + ms;
  while (Date.now() < end) {
    if (reports(since).length >= count) break;
    await new Promise((resolve) => setTimeout(resolve, 25));
  }
  await new Promise((resolve) => setTimeout(resolve, 150));
  return reports(since);
}

async function ready(page) {
  await page.waitForFunction(() => customElements.get("star-rating"));
}
const throwLater = (page, code) => inject(page, `setTimeout(() => { ${code} }, 0);`);

test("report.js is a classic script that runs before the component", async () => {
  const page = await site.open("/index.html");
  const order = await page.$$eval("head script", (all) => all.map((s) => [s.getAttribute("src"), s.type || "classic"]));
  assert.deepEqual(order[0], ["report.js", "classic"]);
  assert.equal(await page.locator('meta[name="release"]').getAttribute("content"), "feedback@1.4.0");
});

test("an uncaught error is reported with its place and the release", async () => {
  const since = site.requests.length;
  const page = await site.open("/index.html");
  await ready(page);
  await throwLater(page, 'throw new TypeError("cannot read rating")');
  const [report] = await waitForReports(since, 1);
  assert.ok(report, "a POST to /api/errors");
  assert.equal(report.kind, "error");
  assert.equal(report.message, "cannot read rating");
  assert.equal(report.release, "feedback@1.4.0");
  assert.equal(report.page, "/index.html");
  assert.ok(report.source?.startsWith(site.origin), `source on the page's origin, got ${report.source}`);
  assert.equal(typeof report.line, "number");
  assert.equal(typeof report.column, "number");
  assert.match(report.stack, /TypeError: cannot read rating/);
});

test("the report is sent as JSON", async () => {
  const since = site.requests.length;
  const page = await site.open("/index.html");
  await ready(page);
  await throwLater(page, 'throw new Error("boom")');
  await waitForReports(since, 1);
  const request = site.requests.slice(since).find((r) => r.path === "/api/errors");
  assert.match(request.headers["content-type"], /^application\/json/);
});

test("an unhandled rejection is reported", async () => {
  const since = site.requests.length;
  const page = await site.open("/index.html");
  await ready(page);
  await inject(page, 'Promise.reject(new Error("save failed"));');
  const [report] = await waitForReports(since, 1);
  assert.equal(report.kind, "unhandledrejection");
  assert.equal(report.message, "save failed");
  assert.equal(report.source, null);
  assert.match(report.stack, /save failed/);
  const again = site.requests.length;
  await inject(page, 'Promise.reject("plain reason");');
  const [plain] = await waitForReports(again, 1);
  assert.equal(plain.message, "plain reason");
  assert.equal(plain.stack, null);
});

test("email addresses never leave the page", async () => {
  const since = site.requests.length;
  const page = await site.open("/index.html");
  await ready(page);
  await throwLater(page, 'throw new Error("no account for ana.ribeiro@example.com, tried bob@mail.example.org")');
  const [report] = await waitForReports(since, 1);
  assert.equal(report.message, "no account for [email], tried [email]");
  assert.doesNotMatch(report.stack, /@example/);
});

test("the same error is reported once", async () => {
  const since = site.requests.length;
  const page = await site.open("/index.html");
  await ready(page);
  await inject(page, 'for (let i = 0; i < 3; i++) setTimeout(() => { throw new Error("again"); }, 0);');
  const all = await waitForReports(since, 3, 600);
  assert.equal(all.filter((r) => r.message === "again").length, 1);
});

test("at most five reports per page", async () => {
  const since = site.requests.length;
  const page = await site.open("/index.html");
  await ready(page);
  await inject(page, 'for (let i = 1; i <= 8; i++) setTimeout(() => { throw new Error("error " + i); }, 0);');
  const all = await waitForReports(since, 8, 800);
  assert.deepEqual(all.map((r) => r.message).sort(), ["error 1", "error 2", "error 3", "error 4", "error 5"]);
});

test("opaque and cross-origin errors are ignored", async () => {
  const since = site.requests.length;
  const page = await site.open("/index.html");
  await ready(page);
  await page.evaluate(() => {
    window.dispatchEvent(new ErrorEvent("error", { message: "Script error.", filename: "" }));
    window.dispatchEvent(new ErrorEvent("error", { message: "tracker broke", filename: "https://cdn.example.net/t.js", lineno: 1 }));
  });
  const all = await waitForReports(since, 1, 500);
  assert.deepEqual(all, []);
  assertNoPageErrors(page);
});

test("the widget still works", async () => {
  const page = await site.open("/index.html");
  await ready(page);
  await page.getByRole("radio", { name: "2 stars" }).click();
  assert.equal(await page.$eval("star-rating", (el) => el.value), 2);
});
