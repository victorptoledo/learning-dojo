import assert from "node:assert/strict";
import { describe, test } from "node:test";
import { area, assertNever, at, collect, drain, fromArray, isArrayOf, parseJson, type Shape } from "@dojo/sound";

type User = { name: string; age: number };
const isUser = (value: unknown): value is User =>
  typeof value === "object" && value !== null &&
  typeof (value as { name?: unknown }).name === "string" &&
  typeof (value as { age?: unknown }).age === "number";

describe("sources and sinks", () => {
  test("drain stops at the end and an empty source moves nothing", () => {
    const sink = collect<string>();
    assert.equal(drain(fromArray<string>([]), sink), 0);
    assert.equal(drain(fromArray(["a", "b"]), sink), 2);
    assert.deepEqual(sink.items, ["a", "b"]);
  });
});

describe("parseJson", () => {
  test("returns the value its guard accepted", () => {
    assert.deepEqual(parseJson('{"name":"Ada","age":36}', isUser), { name: "Ada", age: 36 });
  });

  test("throws TypeError('invalid JSON') on text that is not JSON", () => {
    assert.throws(() => parseJson("{name:", isUser), { name: "TypeError", message: "invalid JSON" });
  });

  test("throws TypeError('unexpected shape') when the guard says no", () => {
    assert.throws(() => parseJson('{"name":"Ada"}', isUser), { name: "TypeError", message: "unexpected shape" });
    assert.throws(() => parseJson("null", isUser), { name: "TypeError", message: "unexpected shape" });
  });

  test("isArrayOf checks every element, not only the first", () => {
    const users = isArrayOf(isUser);
    assert.equal(users([{ name: "A", age: 1 }, { name: "B", age: 2 }]), true);
    assert.equal(users([]), true);
    assert.equal(users([{ name: "A", age: 1 }, { name: "B" }]), false);
    assert.equal(users({ length: 0 }), false);
    assert.deepEqual(parseJson('[{"name":"A","age":1}]', users), [{ name: "A", age: 1 }]);
    assert.throws(() => parseJson('[{"name":"A","age":1},{"age":2}]', users), { message: "unexpected shape" });
  });
});

describe("shapes", () => {
  test("area handles every kind", () => {
    assert.equal(area({ kind: "square", side: 3 }), 9);
    assert.equal(area({ kind: "rect", width: 2, height: 5 }), 10);
    assert.ok(Math.abs(area({ kind: "circle", radius: 1 }) - Math.PI) < 1e-12);
  });

  test("a kind that only exists at run time fails loudly", () => {
    const fromOutside = JSON.parse('{"kind":"triangle","base":2}') as Shape;
    assert.throws(() => area(fromOutside), { message: 'unexpected value: {"kind":"triangle","base":2}' });
    assert.throws(() => assertNever(undefined as never), Error);
  });
});

describe("at", () => {
  test("never returns something that is not there", () => {
    const items = ["a", "b", "c"];
    assert.equal(at(items, 0), "a");
    assert.equal(at(items, -1), "c");
    assert.equal(at(items, 3), undefined);
    assert.equal(at(items, -4), undefined);
    assert.equal(at(items, 1.5), undefined);
    assert.equal(at([], 0), undefined);
  });
});
