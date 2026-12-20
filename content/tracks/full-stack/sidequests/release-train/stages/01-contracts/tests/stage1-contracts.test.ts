import assert from "node:assert/strict";
import { test } from "node:test";
import { eachLike, exampleOf, type Interaction, like, matchBody, type Request, type Response, regex, verifyContract } from "../release.ts";

const ORDER = {
  id: regex("ord_[0-9a-z]+", "ord_1"),
  status: "paid",
  total: like(1999),
  lines: eachLike({ sku: like("book"), qty: like(1) }),
};

test("the consumer's mock answers with the examples", () => {
  assert.deepEqual(exampleOf(ORDER), { id: "ord_1", status: "paid", total: 1999, lines: [{ sku: "book", qty: 1 }] });
  assert.deepEqual(exampleOf(eachLike(like(0), 3)), [0, 0, 0]);
  assert.deepEqual(exampleOf([1, like("a")]), [1, "a"]);
});

test("matchers check shape, not values", () => {
  const actual = { id: "ord_9x", status: "paid", total: 4500, lines: [{ sku: "pen", qty: 3, extra: true }, { sku: "ink", qty: 1 }], more: 1 };
  assert.deepEqual(matchBody(ORDER, actual), []);
  assert.deepEqual(matchBody(like({ a: 1, b: ["x"] }), { a: 2, b: ["y", "z"], c: 0 }), []);
});

test("every mismatch is reported with its path", () => {
  const actual = { id: "ORD-9", status: "pending", total: "45.00", lines: [{ sku: "pen" }, { sku: 7, qty: 1 }] };
  assert.deepEqual(matchBody(ORDER, actual), [
    '$.id: "ORD-9" does not match /ord_[0-9a-z]+/',
    '$.status: expected "paid", got "pending"',
    "$.total: expected number, got string",
    "$.lines[0].qty: missing",
    "$.lines[1].sku: expected string, got number",
  ]);
  assert.deepEqual(matchBody(eachLike(like(1), 2), [1]), ["$: expected at least 2 items, got 1"]);
  assert.deepEqual(matchBody(eachLike(like(1)), "nope"), ["$: expected array, got string"]);
  assert.deepEqual(matchBody({ a: 1 }, null), ["$: expected object, got null"]);
  assert.deepEqual(matchBody(like({ a: { b: 1 } }), { a: {} }), ["$.a.b: missing"]);
  assert.deepEqual(matchBody([1, 2], [1]), ["$: expected [1,2], got [1]"]);
});

const CONTRACT: Interaction[] = [
  { description: "an existing order", request: { method: "GET", path: "/orders/ord_1" }, response: { status: 200, body: ORDER } },
  { description: "a missing order", request: { method: "GET", path: "/orders/ord_404" }, response: { status: 404, body: { error: like("text") } } },
  { description: "cancelling", request: { method: "DELETE", path: "/orders/ord_1" }, response: { status: 204 } },
];

test("the provider is verified against the consumer's contract", async () => {
  const good = async (r: Request): Promise<Response> => {
    if (r.method === "DELETE") return { status: 204 };
    if (r.path.endsWith("404")) return { status: 404, body: { error: "no such order" } };
    return { status: 200, body: { id: "ord_1", status: "paid", total: 10, currency: "EUR", lines: [{ sku: "a", qty: 1 }] } };
  };
  assert.deepEqual((await verifyContract(CONTRACT, good)).map((v) => v.ok), [true, true, true]);
});

test("a provider change that breaks a consumer is caught before release", async () => {
  const renamed = async (r: Request): Promise<Response> => {
    if (r.method === "DELETE") throw new Error("not implemented");
    if (r.path.endsWith("404")) return { status: 410, body: { message: "gone" } };
    return { status: 200, body: { id: "ord_1", status: "paid", amount: 10, lines: [] } };
  };
  assert.deepEqual(await verifyContract(CONTRACT, renamed), [
    { description: "an existing order", ok: false, problems: ["$.total: missing", "$.lines: expected at least 1 items, got 0"] },
    { description: "a missing order", ok: false, problems: ["status: expected 404, got 410", "$.error: missing"] },
    { description: "cancelling", ok: false, problems: ["handler failed: not implemented"] },
  ]);
});
