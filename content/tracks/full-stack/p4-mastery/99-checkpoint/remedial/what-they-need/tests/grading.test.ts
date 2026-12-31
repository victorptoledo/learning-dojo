import assert from "node:assert/strict";
import { test } from "node:test";
import { canRelease, check, type Contract, type Need } from "../contract.ts";

test("simple values", () => {
  assert.deepEqual(check("string", ""), []);
  assert.deepEqual(check("number", 0), []);
  assert.deepEqual(check("boolean", false), []);
  assert.deepEqual(check("number", "7"), ["(root): expected number, got string"]);
  assert.deepEqual(check("string", null), ["(root): expected string, got null"]);
  assert.deepEqual(check("boolean", [1]), ["(root): expected boolean, got list"]);
  assert.deepEqual(check("string", undefined), ["(root): missing"]);
});

test("any and maybe", () => {
  assert.deepEqual(check("any", null), []);
  assert.deepEqual(check("any", undefined), ["(root): missing"]);
  const need: Need = { fields: { a: { maybe: "number" }, b: { maybe: { list: "string" } } } };
  assert.deepEqual(check(need, {}), []);
  assert.deepEqual(check(need, { a: null, b: [] }), []);
  assert.deepEqual(check(need, { a: "x", b: ["ok", 5] }), ["a: expected number, got string", "b[1]: expected string, got number"]);
});

test("deep inside, all problems in order", () => {
  const need: Need = { fields: { user: { fields: { name: "string", age: "number" } }, songs: { list: { fields: { title: "string", tags: { list: "string" } } } } } };
  const value = { songs: [{ title: "A", tags: [] }, { tags: ["x", null] }, { title: null, tags: "x", more: 1 }], user: { age: "40" } };
  assert.deepEqual(check(need, value), [
    "user.name: missing",
    "user.age: expected number, got string",
    "songs[1].title: missing",
    "songs[1].tags[1]: expected string, got null",
    "songs[2].title: expected string, got null",
    "songs[2].tags: expected list, got string",
  ]);
});

test("not deeper when it is something else", () => {
  assert.deepEqual(check({ list: "string" }, {}), ["(root): expected list, got object"]);
  assert.deepEqual(check({ fields: { a: "string", b: "string" } }, []), ["(root): expected object, got list"]);
  assert.deepEqual(check({ fields: { a: { fields: { b: "any" } } } }, { a: null }), ["a: expected object, got null"]);
  assert.deepEqual(check({ list: { list: "number" } }, [[1], [2, "3"]]), ["[1][1]: expected number, got string"]);
});

test("names that every object has", () => {
  const need = JSON.parse('{"fields": {"toString": "any", "constructor": "any"}}') as Need;
  assert.deepEqual(check(need, {}), ["toString: missing", "constructor: missing"]);
});

test("may we release", () => {
  const contract = (reader: string, endpoint: string, need: Need, live = true): Contract => ({ reader, endpoint, need, live });
  const contracts = [
    contract("phone-app", "GET /me", { fields: { userName: "string", id: "number" } }),
    contract("old-app", "GET /me", { fields: { nick: "string" } }, false),
    contract("web", "GET /songs", { list: "any" }),
    contract("tv", "GET /films", "any"),
  ];
  assert.deepEqual(canRelease(contracts, { "GET /me": { name: "Ada", id: "1" }, "GET /songs": [] }), {
    ok: false,
    blocked: ["phone-app GET /me: userName: missing", "phone-app GET /me: id: expected number, got string", "tv GET /films: no such endpoint"],
    warnings: ["old-app GET /me: nick: missing"],
  });
  assert.deepEqual(canRelease(contracts.slice(0, 3), { "GET /me": { userName: "Ada", id: 1 }, "GET /songs": [] }), {
    ok: true,
    blocked: [],
    warnings: ["old-app GET /me: nick: missing"],
  });
  assert.deepEqual(canRelease([], {}), { ok: true, blocked: [], warnings: [] });
});
