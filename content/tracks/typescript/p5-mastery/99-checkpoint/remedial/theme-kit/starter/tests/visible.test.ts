import assert from "node:assert/strict";
import { test } from "node:test";
import { createTheme, defineTheme } from "@dojo/flags";

test("the first choice is the default", () => {
  const client = createTheme(defineTheme({ color: ["blue", "red"] }));
  assert.equal(client.get("color"), "blue");
});
