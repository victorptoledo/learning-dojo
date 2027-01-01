import type { TestContext } from "node:test";
import assert from "node:assert/strict";
import { test } from "node:test";
import { createApi } from "../api.ts";
import { DocumentStore } from "../documents.ts";
import { type Answer, serve } from "./client.ts";

const README = "/documents/readme";
const SEEDED = "Wed, 01 Apr 2026 12:00:00 GMT";

const etagOf = (answer: Answer) => answer.headers.get("ETag") ?? "no ETag";

async function start(t: TestContext) {
  const send = await serve(t, createApi(new DocumentStore()));
  const get = (path: string, headers = {}) => send("GET", path, undefined, headers);
  const remove = (path: string, headers = {}) => send("DELETE", path, undefined, headers);
  const replace = (path: string, ifMatch: string | null, title = "Changed") =>
    send("PUT", path, { title, body: "edited" }, ifMatch === null ? {} : { "If-Match": ifMatch });
  /** The path and the ETag of a new document. */
  const create = async (title = "Plan") => {
    const answer = await send("POST", "/documents", { title, body: "first draft" });
    assert.equal(answer.status, 201);
    assert.ok(answer.headers.has("ETag"));
    return { path: answer.headers.get("Location") ?? "", etag: etagOf(answer) };
  };
  return { get, remove, replace, create };
}

function problem(answer: Answer, status: number, type: string) {
  assert.equal(answer.status, status, answer.text);
  assert.match(answer.headers.get("Content-Type") ?? "", /^application\/problem\+json/);
  assert.equal(answer.json.type, `https://api.dojo.example/problems/${type}`);
}

test("a read carries a strong ETag, Last-Modified and a revalidate policy", async (t) => {
  const { get } = await start(t);
  const answer = await get(README);
  assert.equal(answer.status, 200);
  assert.match(etagOf(answer), /^"[^"]+"$/);
  assert.equal(answer.headers.get("Last-Modified"), SEEDED);
  assert.match(answer.headers.get("Cache-Control") ?? "", /no-cache/);
  assert.equal(answer.json.title, "README");
});

test("If-None-Match with the current ETag is a 304 without a body", async (t) => {
  const { get } = await start(t);
  const first = await get(README);
  const again = await get(README, { "If-None-Match": etagOf(first) });
  assert.equal(again.status, 304);
  assert.equal(again.text, "");
  for (const name of ["ETag", "Last-Modified", "Cache-Control"]) {
    assert.equal(again.headers.get(name), first.headers.get(name), name);
  }
});

test("If-None-Match takes lists, weak tags and a star", async (t) => {
  const { get } = await start(t);
  const etag = etagOf(await get(README));
  for (const tags of [`"nope", ${etag}`, `W/${etag}`, "*"]) {
    assert.equal((await get(README, { "If-None-Match": tags })).status, 304, tags);
  }
  const other = await get(README, { "If-None-Match": '"nope"' });
  assert.equal(other.status, 200);
  assert.equal(other.json.id, "readme");
});

test("If-Modified-Since works when there is no If-None-Match", async (t) => {
  const { get } = await start(t);
  assert.equal((await get(README, { "If-Modified-Since": SEEDED })).status, 304);
  assert.equal((await get(README, { "If-Modified-Since": "Tue, 31 Mar 2026 12:00:00 GMT" })).status, 200);
  assert.equal((await get(README, { "If-Modified-Since": SEEDED, "If-None-Match": '"nope"' })).status, 200);
});

test("a change without If-Match is a 428 and changes nothing", async (t) => {
  const { get, replace, create } = await start(t);
  const { path } = await create();
  problem(await replace(path, null), 428, "precondition-required");
  assert.equal((await get(path)).json.title, "Plan");
});

test("a change with the current ETag succeeds and gets a new ETag", async (t) => {
  const { get, replace, create } = await start(t);
  const { path, etag } = await create();
  const changed = await replace(path, etag, "Plan v2");
  assert.equal(changed.status, 200);
  assert.equal(changed.json.title, "Plan v2");
  assert.notEqual(etagOf(changed), etag);
  const again = await get(path, { "If-None-Match": etag });
  assert.equal(again.status, 200);
  assert.equal(etagOf(again), etagOf(changed));
});

test("the second of two editors gets a 412 instead of a lost update", async (t) => {
  const { get, replace, create } = await start(t);
  const { path } = await create();
  const readByAlice = etagOf(await get(path));
  const readByBob = etagOf(await get(path));
  assert.equal((await replace(path, readByAlice, "Alice's edit")).status, 200);
  problem(await replace(path, readByBob, "Bob's edit"), 412, "precondition-failed");
  assert.equal((await get(path)).json.title, "Alice's edit");
});

test("If-Match compares strongly, and accepts a list and a star", async (t) => {
  const { replace, create } = await start(t);
  const { path, etag } = await create();
  problem(await replace(path, `W/${etag}`), 412, "precondition-failed");
  assert.equal((await replace(path, `"other", ${etag}`)).status, 200);
  assert.equal((await replace(path, "*")).status, 200);
});

test("delete needs the current ETag too", async (t) => {
  const { get, remove, replace, create } = await start(t);
  const { path, etag } = await create();
  problem(await remove(path), 428, "precondition-required");
  const current = etagOf(await replace(path, etag));
  problem(await remove(path, { "If-Match": etag }), 412, "precondition-failed");
  assert.equal((await remove(path, { "If-Match": current })).status, 204);
  problem(await get(path), 404, "document-not-found");
});
