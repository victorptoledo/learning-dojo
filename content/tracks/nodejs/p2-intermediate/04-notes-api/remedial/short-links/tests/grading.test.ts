import assert from "node:assert/strict";
import type { Server } from "node:http";
import type { AddressInfo } from "node:net";
import { after, before, test } from "node:test";
import { createApp } from "../app.ts";

let server: Server;
let base = "";
let next = 0;

before(async () => {
  server = createApp(() => `c${(next += 1)}`);
  await new Promise<void>((resolve) => server.listen(0, "127.0.0.1", resolve));
  base = `http://127.0.0.1:${(server.address() as AddressInfo).port}`;
});

after(() => {
  server.closeAllConnections();
  server.close();
});

const ask = (path: string, method = "GET", body?: string) =>
  fetch(`${base}${path}`, { method, redirect: "manual", ...(body === undefined ? {} : { body }) });

test("every address gets its own code, in the body and in Location", async () => {
  const first = await ask("/", "POST", "http://one.example");
  const second = await ask("/", "POST", "  http://two.example/x y\n");
  assert.equal(await first.text(), `${first.headers.get("location")}\n`);
  assert.match(first.headers.get("content-type") ?? "", /^text\/plain/);
  assert.notEqual(first.headers.get("location"), second.headers.get("location"));
  const one = await ask(first.headers.get("location") ?? "");
  assert.equal(one.headers.get("location"), "http://one.example/");
  const two = await ask(`${second.headers.get("location")}?from=mail`);
  assert.equal(two.status, 302);
  assert.equal(two.headers.get("location"), "http://two.example/x%20y");
});

test("HEAD answers like GET", async () => {
  const made = await ask("/", "POST", "http://head.example/");
  const found = await ask(made.headers.get("location") ?? "", "HEAD");
  assert.equal(found.status, 302);
  assert.equal(found.headers.get("location"), "http://head.example/");
});

test("400 for what is not a web address", async () => {
  for (const body of ["hello", "", "javascript:alert(1)", "ftp://files.example/a", "example.com"]) {
    const answer = await ask("/", "POST", body);
    assert.equal(answer.status, 400, body);
    assert.equal(await answer.text(), "not a web address\n");
  }
});

test("404 for an unknown code", async () => {
  const answer = await ask("/nope");
  assert.equal(answer.status, 404);
  assert.equal(await answer.text(), "not found\n");
  assert.equal((await ask("/toString")).status, 404);
});

test("405 with Allow for other methods", async () => {
  const root = await ask("/");
  assert.equal(root.status, 405);
  assert.equal(root.headers.get("allow"), "POST");
  const code = await ask("/abc", "DELETE");
  assert.equal(code.status, 405);
  assert.equal(code.headers.get("allow"), "GET, HEAD");
  assert.equal(await code.text(), "method not allowed\n");
});
