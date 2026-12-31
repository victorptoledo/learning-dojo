import assert from "node:assert/strict";
import { test } from "node:test";
import { createHmac } from "node:crypto";
import type { Permission } from "../check.ts";
import { MAX_TTL, ValetKeys } from "../valetKeys.ts";
import { FakeClock } from "./fakeClock.ts";

const SECRET = Buffer.from("0123456789abcdef0123456789abcdef");
const MINUTE = 60_000;

function setup() {
  const clock = new FakeClock();
  return { clock, keys: new ValetKeys(SECRET, clock.now) };
}

test("the url has the documented shape and signature", () => {
  const { clock, keys } = setup();
  const url = keys.issue("photos/2026/a.jpg", "read", 5 * MINUTE, 2048);
  const exp = clock.now() / 1000 + 300;
  const sig = createHmac("sha256", SECRET).update(`photos/2026/a.jpg\nread\n${exp}\n2048`).digest("hex");
  assert.equal(url, `/objects/photos/2026/a.jpg?perm=read&exp=${exp}&max=2048&sig=${sig}`);
});

test("any change to the signed fields breaks the signature", () => {
  const { clock, keys } = setup();
  const url = keys.issue("uploads/cat.jpg", "read", 10 * MINUTE, 1000);
  assert.equal(keys.verify(url, "read", 0), "ok");
  const exp = clock.now() / 1000 + 600;
  const changes: [string, string, Permission][] = [
    ["uploads/cat.jpg", "uploads/dog.jpg", "read"],
    ["perm=read", "perm=write", "write"],
    [`exp=${exp}`, `exp=${exp + 86_400}`, "read"],
    ["sig=", "sig=0", "read"],
  ];
  for (const [from, to, needed] of changes) {
    assert.equal(keys.verify(url.replace(from, to), needed, 0), "bad-signature", to);
  }
  assert.equal(new ValetKeys(Buffer.alloc(32, "f"), clock.now).verify(url, "read", 0), "bad-signature");
});

test("the key expires at its second", () => {
  const { clock, keys } = setup();
  const url = keys.issue("a.txt", "read", 30_000, 10);
  clock.advance(29_000);
  assert.equal(keys.verify(url, "read", 1), "ok");
  clock.advance(1_000);
  assert.equal(keys.verify(url, "read", 1), "expired");
});

test("permission and size are enforced after the signature and expiry", () => {
  const { clock, keys } = setup();
  const url = keys.issue("in/report.pdf", "write", MINUTE, 100);
  assert.equal(keys.verify(url, "read", 101), "wrong-permission");
  assert.equal(keys.verify(url, "write", 100), "ok");
  assert.equal(keys.verify(url, "write", 101), "too-large");
  clock.advance(2 * MINUTE);
  assert.equal(keys.verify(url, "read", 101), "expired");
});

test("the parameters may come in any order", () => {
  const { keys } = setup();
  const [path, query] = keys.issue("a.txt", "read", MINUTE, 10).split("?");
  assert.equal(keys.verify(`${path}?${query!.split("&").reverse().join("&")}`, "read", 0), "ok");
});

test("urls that do not parse are malformed", () => {
  const { keys } = setup();
  const url = keys.issue("a.txt", "read", MINUTE, 10);
  for (const bad of [
    "",
    url.replace("/objects/", "/files/"),
    url.slice(0, url.indexOf("?")),
    url.replace("&max=10", ""),
    `${url}&max=10`,
    `${url}&debug=1`,
    url.replace("max=10", "max=ten"),
    url.replace("max=10", "max="),
    url.replace("perm=read", "perm=admin"),
    url.replace("/objects/a.txt", "/objects/../etc/passwd"),
  ]) {
    assert.equal(keys.verify(bad, "read", 0), "malformed", bad);
  }
});

test("issue refuses wide or long-lived keys", () => {
  const { keys } = setup();
  assert.throws(() => keys.issue("a.txt", "read", MAX_TTL + 1, 10), RangeError);
  assert.throws(() => keys.issue("a.txt", "read", 0, 10), RangeError);
  assert.throws(() => keys.issue("a.txt", "read", MINUTE, 0), RangeError);
  for (const bad of ["", "../secret", "a/../b", "/abs", "a//b", "a b", "a?b", "a&sig=x", "a\n", "a".repeat(257)]) {
    assert.throws(() => keys.issue(bad, "read", MINUTE, 10), RangeError, bad);
  }
  assert.ok(keys.issue("a".repeat(256), "read", MAX_TTL, 10).startsWith("/objects/aaa"));
});

test("the secret must be long and is copied", () => {
  const { clock } = setup();
  assert.throws(() => new ValetKeys(new Uint8Array(31), clock.now), RangeError);
  const secret = Uint8Array.from(SECRET);
  const own = new ValetKeys(secret, clock.now);
  const url = own.issue("a.txt", "read", MINUTE, 10);
  secret[0] = 0;
  assert.equal(own.verify(url, "read", 0), "ok");
});
