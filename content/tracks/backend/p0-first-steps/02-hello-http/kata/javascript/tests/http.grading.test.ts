import type { TestContext } from "node:test";
import assert from "node:assert/strict";
import { test } from "node:test";
import { createApi } from "../api.ts";
import { ArticleStore } from "../articles.ts";
import { serve } from "./client.ts";

/** Every test starts from the two original articles. */
async function start(t: TestContext) {
  const send = await serve(t, createApi(new ArticleStore()));
  const get = (path: string, headers = {}) => send("GET", path, undefined, headers);
  const put = (id: number, title: string, headers = {}) =>
    send("PUT", `/articles/${id}`, { title, body: "text" }, headers);
  return { send, get, put };
}

test("GET answers JSON with an ETag and Cache-Control", async (t) => {
  const { get } = await start(t);
  const { status, headers, json } = await get("/articles/1");
  assert.equal(status, 200);
  assert.match(headers.get("Content-Type") ?? "", /^application\/json/);
  assert.equal(headers.get("ETag"), '"v1"');
  assert.equal(headers.get("Cache-Control"), "max-age=60");
  assert.equal(json.title, "Hello, HTTP");
});

test("a matching If-None-Match is a 304 without a body", async (t) => {
  const { get } = await start(t);
  const same = await get("/articles/2", { "If-None-Match": '"v1"' });
  assert.equal(same.status, 304);
  assert.equal(same.headers.get("ETag"), '"v1"');
  assert.equal(same.text, "");
  assert.equal((await get("/articles/2", { "If-None-Match": '"v0"' })).status, 200);
});

test("HEAD gives the same headers and no body", async (t) => {
  const { send } = await start(t);
  const { status, headers, text } = await send("HEAD", "/articles/1");
  assert.equal(status, 200);
  assert.equal(headers.get("ETag"), '"v1"');
  assert.equal(headers.get("Cache-Control"), "max-age=60");
  assert.equal(text, "");
});

test("unknown articles are 404", async (t) => {
  const { get, put } = await start(t);
  assert.equal((await get("/articles/99")).status, 404);
  assert.equal((await put(99, "t")).status, 404);
  assert.equal((await get("/articles/1")).status, 200);
});

test("PUT creates a new version with a new ETag", async (t) => {
  const { get, put } = await start(t);
  const saved = await put(1, "New");
  assert.equal(saved.status, 200);
  assert.equal(saved.headers.get("ETag"), '"v2"');
  assert.equal(saved.json.version, 2);
  const again = await get("/articles/1", { "If-None-Match": '"v1"' });
  assert.equal(again.status, 200);
  assert.equal(again.json.title, "New");
});

test("PUT with a stale If-Match is a 412 and changes nothing", async (t) => {
  const { get, put } = await start(t);
  assert.equal((await put(2, "Lost", { "If-Match": '"v7"' })).status, 412);
  assert.equal((await get("/articles/2")).json.title, "Caching");
  assert.equal((await put(2, "Kept", { "If-Match": '"v1"' })).status, 200);
});

test("methods and content types that are not supported say so", async (t) => {
  const { send, put } = await start(t);
  const deleted = await send("DELETE", "/articles/1");
  assert.equal(deleted.status, 405);
  assert.match(deleted.headers.get("Allow") ?? "", /GET/);
  assert.equal((await send("PUT", "/articles/1", "title=x", { "Content-Type": "text/plain" })).status, 415);
  assert.equal((await put(1, "New", { "Content-Type": "application/json; charset=utf-8" })).status, 200);
});
