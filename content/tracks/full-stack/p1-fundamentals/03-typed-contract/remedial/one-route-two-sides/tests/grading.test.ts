import assert from "node:assert/strict";
import { test } from "node:test";
import { buildUrl, matchUrl } from "../route.ts";

test("values stay in their part", () => {
  assert.equal(buildUrl("/bands/:name", { name: "AC/DC?#ü" }), "/bands/AC%2FDC%3F%23%C3%BC");
  assert.equal(buildUrl("/", {}), "/");
  assert.equal(buildUrl("/a/:x/b/:y", { y: ":x", x: "..." }), "/a/.../b/%3Ax");
});

test("values that would change the route", () => {
  for (const name of ["", ".", ".."]) {
    assert.throws(() => buildUrl("/bands/:name", { name }), RangeError);
  }
});

test("addresses that fit", () => {
  assert.deepEqual(matchUrl("/bands/:name", "/bands/AC%2FDC?sort=year/1"), { name: "AC/DC" });
  assert.deepEqual(matchUrl("/a/:x/b/:y", "/a/1/b/2"), { x: "1", y: "2" });
  assert.deepEqual(matchUrl("/", "/?a=1"), {});
});

test("addresses that do not fit", () => {
  for (const url of ["/bands", "/bands/", "/bands/a/", "/bands/a/b", "/Bands/a", "/songs/a", "bands/a", "/bands/%zz", ""]) {
    assert.equal(matchUrl("/bands/:name", url), null, url);
  }
});

test("there and back with strange values", () => {
  for (const name of ["100%", "a b+c", "日本", ":name", "x=1&y=2", "%2F"]) {
    assert.deepEqual(matchUrl("/bands/:name", buildUrl("/bands/:name", { name })), { name });
  }
});
