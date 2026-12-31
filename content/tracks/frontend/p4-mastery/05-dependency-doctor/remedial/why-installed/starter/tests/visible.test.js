import assert from "node:assert/strict";
import { test } from "node:test";
import { resolve, why } from "../why.js";

const lock = {
  packages: {
    "": { dependencies: { app: "^1.0.0" }, devDependencies: { tool: "^2.0.0" } },
    "node_modules/app": { version: "1.2.0", dependencies: { ms: "^2.0.0" } },
    "node_modules/tool": { version: "2.0.0", dependencies: { ms: "^1.0.0" } },
    "node_modules/ms": { version: "2.1.3" },
    "node_modules/tool/node_modules/ms": { version: "1.0.0" },
  },
};

test("the nearest copy wins", () => {
  assert.equal(resolve(lock, "node_modules/tool", "ms"), "node_modules/tool/node_modules/ms");
  assert.equal(resolve(lock, "node_modules/app", "ms"), "node_modules/ms");
});

test("the example of the README", () => {
  assert.deepEqual(why(lock, "ms"), [["app@1.2.0", "ms@2.1.3"], ["tool@2.0.0", "ms@1.0.0"]]);
});
