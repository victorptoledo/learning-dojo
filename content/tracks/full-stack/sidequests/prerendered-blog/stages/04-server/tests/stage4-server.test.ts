import assert from "node:assert/strict";
import type { AddressInfo } from "node:net";
import { after, test } from "node:test";
import { Isr, createSite, etagOf, type Rendered } from "../site.ts";

const servers: { close(): void; closeAllConnections(): void }[] = [];
after(() => {
  for (const server of servers) {
    server.closeAllConnections();
    server.close();
  }
});

let version = 0;
const known = new Set(["/", "/posts/hello-world.html"]);

async function render(path: string): Promise<Rendered | null> {
  if (!known.has(path)) {
    return null;
  }
  version++;
  return { html: `<h1>${path} v${version}</h1>`, tags: path === "/" ? ["home"] : ["posts"] };
}

async function start(secret = "s3cret") {
  const time = { now: 0 };
  const isr = new Isr(render, () => time.now, 60);
  const server = createSite(isr, secret);
  servers.push(server);
  await new Promise<void>((resolve) => server.listen(0, "127.0.0.1", resolve));
  const base = `http://127.0.0.1:${(server.address() as AddressInfo).port}`;
  return { isr, time, call: (path: string, init?: RequestInit) => fetch(base + path, init) };
}

test("a page is served as HTML with its cache headers", async () => {
  const { call } = await start();
  const first = await call("/posts/hello-world.html");
  assert.equal(first.status, 200);
  assert.equal(first.headers.get("content-type"), "text/html; charset=utf-8");
  assert.equal(first.headers.get("cache-control"), "public, s-maxage=60, stale-while-revalidate=600");
  assert.equal(first.headers.get("x-cache"), "MISS");
  const html = await first.text();
  assert.match(html, /^<h1>\/posts\/hello-world.html v\d+<\/h1>$/);
  assert.equal(first.headers.get("etag"), etagOf(html));
  assert.match(etagOf(html), /^"[0-9a-f]{16}"$/);

  const second = await call("/posts/hello-world.html");
  assert.equal(second.headers.get("x-cache"), "HIT");
  assert.equal(await second.text(), html);
});

test("a matching If-None-Match gets a 304 without a body", async () => {
  const { call } = await start();
  const first = await call("/");
  const etag = first.headers.get("etag") ?? "";
  await first.text();
  const again = await call("/", { headers: { "if-none-match": etag } });
  assert.equal(again.status, 304);
  assert.equal(again.headers.get("etag"), etag);
  assert.equal(await again.text(), "");
  const other = await call("/", { headers: { "if-none-match": '"something-else"' } });
  assert.equal(other.status, 200);
  await other.text();
});

test("an unknown page is a 404 page", async () => {
  const { call } = await start();
  const missing = await call("/posts/nope.html");
  assert.equal(missing.status, 404);
  assert.equal(missing.headers.get("content-type"), "text/html; charset=utf-8");
  assert.equal(await missing.text(), "<h1>Not found</h1>\n");
});

test("the revalidation hook needs the secret and a tag", async () => {
  const { call } = await start();
  await (await call("/")).text();
  await (await call("/posts/hello-world.html")).text();

  const anonymous = await call("/api/revalidate?tag=posts", { method: "POST" });
  assert.equal(anonymous.status, 401);
  assert.deepEqual(await anonymous.json(), { error: "unauthorized" });

  const wrong = await call("/api/revalidate?tag=posts", { method: "POST", headers: { "x-revalidate-secret": "guess" } });
  assert.equal(wrong.status, 401);
  await wrong.text();

  const noTag = await call("/api/revalidate", { method: "POST", headers: { "x-revalidate-secret": "s3cret" } });
  assert.equal(noTag.status, 400);
  assert.deepEqual(await noTag.json(), { error: "tag is required" });

  const ok = await call("/api/revalidate?tag=posts", { method: "POST", headers: { "x-revalidate-secret": "s3cret" } });
  assert.equal(ok.status, 200);
  assert.deepEqual(await ok.json(), { revalidated: 1 });

  const stale = await call("/posts/hello-world.html");
  assert.equal(stale.headers.get("x-cache"), "STALE");
  await stale.text();
  const home = await call("/");
  assert.equal(home.headers.get("x-cache"), "HIT");
  await home.text();
});

test("pages expire with the clock and come back regenerated", async () => {
  const { call, time, isr } = await start();
  const first = await (await call("/")).text();
  time.now += 60_000;
  const stale = await call("/");
  assert.equal(stale.headers.get("x-cache"), "STALE");
  assert.equal(await stale.text(), first);
  await isr.settled();
  const fresh = await call("/");
  assert.equal(fresh.headers.get("x-cache"), "HIT");
  assert.notEqual(await fresh.text(), first);
});

test("wrong methods are refused with Allow", async () => {
  const { call } = await start();
  const put = await call("/", { method: "PUT" });
  assert.equal(put.status, 405);
  assert.equal(put.headers.get("allow"), "GET, HEAD");
  await put.text();
  const hookGet = await call("/api/revalidate?tag=x");
  assert.equal(hookGet.status, 405);
  assert.equal(hookGet.headers.get("allow"), "POST");
  await hookGet.text();
});
