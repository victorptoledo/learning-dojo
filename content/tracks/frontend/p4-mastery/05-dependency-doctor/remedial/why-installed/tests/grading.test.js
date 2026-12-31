import assert from "node:assert/strict";
import { test } from "node:test";
import { resolve, why } from "../why.js";

const lockOf = (packages) => ({ packages });

test("resolve() climbs from folder to folder", () => {
  const lock = lockOf({
    "": {},
    "node_modules/a": { version: "1.0.0" },
    "node_modules/a/node_modules/b": { version: "1.0.0" },
    "node_modules/a/node_modules/b/node_modules/c": { version: "1.0.0" },
    "node_modules/a/node_modules/d": { version: "2.0.0" },
    "node_modules/d": { version: "1.0.0" },
    "node_modules/e": { version: "1.0.0" },
  });
  const deep = "node_modules/a/node_modules/b/node_modules/c";
  assert.equal(resolve(lock, deep, "d"), "node_modules/a/node_modules/d");
  assert.equal(resolve(lock, deep, "e"), "node_modules/e");
  assert.equal(resolve(lock, deep, "c"), deep);
  assert.equal(resolve(lock, "node_modules/e", "d"), "node_modules/d");
  assert.equal(resolve(lock, "node_modules/e", "b"), null, "a nested package is private");
  assert.equal(resolve(lock, "", "d"), "node_modules/d");
  assert.equal(resolve(lock, "", "nope"), null);
});

test("resolve() with scoped names", () => {
  const lock = lockOf({
    "": {},
    "node_modules/@dojo/ui": { version: "1.0.0" },
    "node_modules/@dojo/ui/node_modules/@dojo/core": { version: "1.0.0" },
    "node_modules/@dojo/core": { version: "2.0.0" },
    "node_modules/ms": { version: "1.0.0" },
  });
  assert.equal(resolve(lock, "node_modules/@dojo/ui", "@dojo/core"), "node_modules/@dojo/ui/node_modules/@dojo/core");
  assert.equal(resolve(lock, "node_modules/@dojo/ui/node_modules/@dojo/core", "ms"), "node_modules/ms");
  assert.equal(resolve(lock, "node_modules/ms", "@dojo/core"), "node_modules/@dojo/core");
});

test("why() finds every way, sorted", () => {
  const lock = lockOf({
    "": { dependencies: { web: "1", ms: "1" }, devDependencies: { bench: "1" } },
    "node_modules/web": { version: "3.0.0", dependencies: { log: "1", "@x/time": "1" } },
    "node_modules/log": { version: "1.1.0", dependencies: { ms: "1" } },
    "node_modules/@x/time": { version: "0.2.0", dependencies: { ms: "1" } },
    "node_modules/bench": { version: "5.0.0", dependencies: { log: "1" } },
    "node_modules/ms": { version: "1.0.0" },
  });
  assert.deepEqual(why(lock, "ms").map((way) => way.join(" > ")), [
    "bench@5.0.0 > log@1.1.0 > ms@1.0.0",
    "ms@1.0.0",
    "web@3.0.0 > @x/time@0.2.0 > ms@1.0.0",
    "web@3.0.0 > log@1.1.0 > ms@1.0.0",
  ]);
  assert.deepEqual(why(lock, "@x/time"), [["web@3.0.0", "@x/time@0.2.0"]]);
});

test("a circle does not hang", { timeout: 5000 }, () => {
  const lock = lockOf({
    "": { dependencies: { a: "1" } },
    "node_modules/a": { version: "1.0.0", dependencies: { b: "1" } },
    "node_modules/b": { version: "1.0.0", dependencies: { a: "1", c: "1" } },
    "node_modules/c": { version: "1.0.0", dependencies: { a: "1" } },
  });
  assert.deepEqual(why(lock, "c"), [["a@1.0.0", "b@1.0.0", "c@1.0.0"]]);
  assert.deepEqual(why(lock, "a"), [["a@1.0.0"]]);
});

test("devDependencies of a package do not count, and missing packages are skipped", () => {
  const lock = lockOf({
    "": { dependencies: { a: "1", gone: "1" } },
    "node_modules/a": { version: "1.0.0", dependencies: { gone: "1" }, devDependencies: { ms: "1" } },
    "node_modules/ms": { version: "1.0.0" },
  });
  assert.deepEqual(why(lock, "ms"), []);
  assert.deepEqual(why(lock, "gone"), []);
  assert.deepEqual(why(lock, "never-heard-of"), []);
});

test("a dependency that is also a devDependency counts once", () => {
  const lock = lockOf({
    "": { dependencies: { a: "1" }, devDependencies: { a: "1" } },
    "node_modules/a": { version: "1.0.0" },
  });
  assert.deepEqual(why(lock, "a"), [["a@1.0.0"]]);
});
