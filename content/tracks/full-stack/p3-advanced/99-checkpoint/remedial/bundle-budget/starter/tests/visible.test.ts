import assert from "node:assert/strict";
import { test } from "node:test";
import { firstLoad, type Files } from "../budget.ts";

test("a lazy file does not count", () => {
  const files: Files = {
    "main.js": { bytes: 40000, imports: ["react.js"], lazy: ["chart.js"] },
    "react.js": { bytes: 140000, imports: [], lazy: [] },
    "chart.js": { bytes: 300000, imports: ["react.js"], lazy: [] },
  };
  assert.deepEqual(firstLoad(files, "main.js"), ["main.js", "react.js"]);
});
