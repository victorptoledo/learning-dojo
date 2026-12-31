import assert from "node:assert/strict";
import { test } from "node:test";
import { check, compare, firstLoad, type Files } from "../budget.ts";

/** "main 40 react,ui | chart" is main.js with 40,000 bytes, two imports and one lazy file. */
function build(...lines: string[]): Files {
  const names = (text: string | undefined) => (text ?? "").trim().split(",").filter(Boolean).map((name) => `${name}.js`);
  return Object.fromEntries(
    lines.map((line) => {
      const [left = "", lazy] = line.split("|");
      const [name, bytes, imports] = left.trim().split(" ");
      return [`${name}.js`, { bytes: Number(bytes) * 1000, imports: names(imports), lazy: names(lazy) }];
    }),
  );
}

const SHOP = build("main 40 react | chart", "react 140", "chart 300 react", "admin 10 chart,table", "table 140 | main");

test("imports of imports", () => {
  assert.deepEqual(firstLoad(SHOP, "admin.js"), ["admin.js", "chart.js", "react.js", "table.js"]);
  assert.deepEqual(firstLoad(SHOP, "react.js"), ["react.js"]);
});

test("circles, and a lazy file that is needed anyway", () => {
  assert.deepEqual(firstLoad(build("a 1 b", "b 1 c", "c 1 a,b"), "b.js"), ["a.js", "b.js", "c.js"]);
  assert.deepEqual(firstLoad(build("a 1 b | c", "b 1 c", "c 1"), "a.js"), ["a.js", "b.js", "c.js"]);
});

test("the budget of each page", () => {
  assert.deepEqual(check(SHOP, { "main.js": 180000, "admin.js": 589999 }), [
    { page: "main.js", bytes: 180000, budget: 180000, ok: true, largest: ["react.js", "main.js"] },
    { page: "admin.js", bytes: 590000, budget: 589999, ok: false, largest: ["chart.js", "react.js", "table.js"] },
  ]);
  assert.deepEqual(check(SHOP, {}), []);
});

test("a line for the pull request", () => {
  const large = build("main 40 react,chart", "react 140", "chart 300 react");
  assert.equal(compare(SHOP, large, "main.js"), "main.js: 180.0 kB → 480.0 kB (+300.0 kB, +167%), new: chart.js");
  assert.equal(compare(large, SHOP, "main.js"), "main.js: 480.0 kB → 180.0 kB (-300.0 kB, -63%), gone: chart.js");
  assert.equal(compare(SHOP, SHOP, "main.js"), "main.js: 180.0 kB, no change");
});

test("files that came and went", () => {
  const before = build("main 1 a,b,c", "a 1", "b 1", "c 2");
  const after = build("main 1 y,x,a", "a 1", "y 1", "x 1.5");
  assert.equal(compare(before, after, "main.js"), "main.js: 5.0 kB → 4.5 kB (-0.5 kB, -10%), new: x.js, y.js, gone: b.js, c.js");
  assert.equal(compare(build("a 2"), build("a 3"), "a.js"), "a.js: 2.0 kB → 3.0 kB (+1.0 kB, +50%)");
  assert.equal(compare({}, build("a 3 b", "b 1"), "a.js"), "a.js: 0.0 kB → 4.0 kB (+4.0 kB, +100%), new: a.js, b.js");
});

test("unknown names", () => {
  assert.throws(() => firstLoad(SHOP, "x.js"), { message: "unknown file: x.js" });
  assert.throws(() => firstLoad(build("a 1 b"), "a.js"), { message: "unknown file: b.js" });
  assert.throws(() => check(SHOP, { "x.js": 1 }), { message: "unknown file: x.js" });
  assert.throws(() => compare(SHOP, {}, "main.js"), { message: "unknown file: main.js" });
});
