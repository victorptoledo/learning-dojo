import assert from "node:assert/strict";
import { test } from "node:test";
import { compare, satisfies } from "../semver.js";
import { checkLock } from "../doctor.js";

test("caret ranges allow minor and patch updates", () => {
  assert.equal(satisfies("1.4.0", "^1.2.3"), true);
  assert.equal(satisfies("2.0.0", "^1.2.3"), false);
});

test("versions compare numerically", () => {
  assert.equal(compare("1.10.0", "1.9.0"), 1);
});

test("a missing package is reported", () => {
  assert.deepEqual(checkLock({ dependencies: { react: "^19.0.0" } }, { packages: { "": {} } }), [
    { name: "react", problem: "missing", range: "^19.0.0" },
  ]);
});
