import assert from "node:assert/strict";
import { test } from "node:test";
import { loadShed, parseTool, Registry } from "../shed.ts";

test("fields are trimmed and zero copies are fine", () => {
  assert.deepEqual(parseTool("  s1 ,Saw,  0 "), {
    ok: true,
    value: { id: "s1", name: "Saw", copies: 0 },
  });
});

test("each problem has its message", () => {
  const cases: [string, string][] = [
    ["h1, Hammer", "expected 3 fields, got 2"],
    ["h1, Hammer, 2, red", "expected 3 fields, got 4"],
    [" , Hammer, 2", "empty id"],
    ["h1, , 2", "empty name"],
    [" , , two", "empty id"],
  ];
  for (const [line, error] of cases) {
    assert.deepEqual(parseTool(line), { ok: false, error }, line);
  }
});

test("copies are digits only", () => {
  for (const copies of ["-1", "1.5", "two", "1e3", "0x10", ""]) {
    assert.deepEqual(parseTool(`h1, Hammer, ${copies}`), {
      ok: false,
      error: `invalid copies: ${copies}`,
    });
  }
});

test("a registry holds anything with an id", () => {
  const registry = new Registry<{ id: string; color: string }>();
  registry.add({ id: "b", color: "red" });
  registry.add({ id: "a", color: "blue" });
  assert.equal(registry.size, 2);
  assert.equal(registry.get("a")?.color, "blue");
  assert.equal(registry.get("z"), undefined);
  assert.deepEqual(registry.all().map((item) => item.id), ["b", "a"]);
});

test("a repeated id is refused and the first item stays", () => {
  const registry = new Registry<{ id: string; n: number }>();
  registry.add({ id: "a", n: 1 });
  assert.throws(() => registry.add({ id: "a", n: 2 }), { message: "duplicate id: a" });
  assert.equal(registry.get("a")?.n, 1);
});

test("the caller cannot change the registry through all()", () => {
  const registry = new Registry<{ id: string }>();
  registry.add({ id: "a" });
  registry.all().pop();
  assert.equal(registry.size, 1);
});

test("two registries share nothing", () => {
  const first = new Registry<{ id: string }>();
  first.add({ id: "a" });
  assert.equal(new Registry<{ id: string }>().size, 0);
});

test("loadShed keeps the good lines and numbers the bad ones", () => {
  const { shed, errors } = loadShed([
    "h1, Hammer, 2",
    "",
    "s1, Saw",
    "h1, Other hammer, 1",
    "s1, Saw, 1",
  ]);
  assert.deepEqual(shed.all().map((tool) => tool.name), ["Hammer", "Saw"]);
  assert.deepEqual(errors, [
    { line: 3, error: "expected 3 fields, got 2" },
    { line: 4, error: "duplicate id: h1" },
  ]);
});
