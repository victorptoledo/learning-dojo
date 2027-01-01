import type { TestContext } from "node:test";
import assert from "node:assert/strict";
import { test } from "node:test";
import { createApi } from "../api.ts";
import { Shortener } from "../shortener.ts";
import { serve } from "./client.ts";

async function start(t: TestContext) {
  const send = await serve(t, createApi(new Shortener()));
  const get = (path: string) => send("GET", path);
  const shorten = (url?: string, code?: string) => send("POST", "/links", { url, code });
  return { get, shorten };
}

test("a custom code redirects with 302 to the target", async (t) => {
  const { get, shorten } = await start(t);
  const created = await shorten("https://example.com/docs?page=2", "docs-2");
  assert.equal(created.status, 201);
  assert.match(created.headers.get("Location") ?? "", /\/links\/docs-2$/);
  assert.deepEqual(created.json, { code: "docs-2", url: "https://example.com/docs?page=2", clicks: 0 });
  const followed = await get("/docs-2");
  assert.equal(followed.status, 302);
  assert.equal(followed.headers.get("Location"), "https://example.com/docs?page=2");
});

test("generated codes are seven letters or digits, and unique", async (t) => {
  const { shorten } = await start(t);
  const codes = new Set<string>();
  for (let i = 0; i < 40; i++) {
    const { json } = await shorten(`https://example.com/${i}`);
    assert.match(json.code, /^[A-Za-z0-9]{7}$/);
    codes.add(json.code);
  }
  assert.equal(codes.size, 40);
});

test("only absolute http and https urls are accepted", async (t) => {
  const { shorten } = await start(t);
  const refused = [
    "ftp://example.com/file",
    "/relative/path",
    "javascript:alert(1)",
    "not a url",
    "https://",
    "https://exam ple.com",
    "",
    undefined,
  ];
  for (const url of refused) assert.equal((await shorten(url)).status, 400, url ?? "no url");
  assert.equal((await shorten("http://example.com")).status, 201);
});

test("custom codes must be valid and free", async (t) => {
  const { get, shorten } = await start(t);
  for (const code of ["ab", "has space", "x".repeat(21), "tab\tcode"]) {
    assert.equal((await shorten("https://example.com", code)).status, 400, code);
  }
  assert.equal((await shorten("https://example.com", "taken-code")).status, 201);
  const taken = await shorten("https://other.com", "taken-code");
  assert.equal(taken.status, 409);
  assert.equal(taken.json.detail, "code taken-code is taken");
  assert.match((await get("/links/taken-code")).json.url, /^https:\/\/example\.com/);
});

test("unknown codes are 404", async (t) => {
  const { get } = await start(t);
  for (const path of ["/nope-nope", "/links/nope-nope"]) {
    const { status, json } = await get(path);
    assert.equal(status, 404);
    assert.equal(json.detail, "no link nope-nope");
  }
});

test("every redirect counts one click, even concurrently", async (t) => {
  const { get, shorten } = await start(t);
  await shorten("https://example.com/hot", "hot-link");
  const answers = await Promise.all(Array.from({ length: 100 }, () => get("/hot-link")));
  assert.ok(answers.every(({ status }) => status === 302));
  assert.equal((await get("/links/hot-link")).json.clicks, 100);
});

test("top lists the most clicked first, and ties by code", async (t) => {
  const { get, shorten } = await start(t);
  for (const [code, clicks] of Object.entries({ "top-d": 1, "top-a": 2, "top-b": 3, "top-c": 2 })) {
    await shorten(`https://example.com/${code}`, code);
    for (let i = 0; i < clicks; i++) await get(`/${code}`);
  }
  const top: { code: string; clicks: number }[] = (await get("/links/top?limit=3")).json;
  assert.deepEqual(
    top.map(({ code, clicks }) => [code, clicks]),
    [
      ["top-b", 3],
      ["top-a", 2],
      ["top-c", 2],
    ],
  );
  assert.equal((await get("/links/top")).json.length, 4);
});

test("a limit out of range is a 400", async (t) => {
  const { get } = await start(t);
  for (const limit of ["0", "-1", "101", "many"]) {
    assert.equal((await get(`/links/top?limit=${limit}`)).status, 400, limit);
  }
});
