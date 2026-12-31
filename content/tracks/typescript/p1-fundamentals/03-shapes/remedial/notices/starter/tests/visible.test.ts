import assert from "node:assert/strict";
import { test } from "node:test";
import { preview } from "../notices.ts";

test("previews an email", () => {
  assert.equal(
    preview({ kind: "email", to: "ada@dojo.dev", subject: "Hello" }),
    "Email to ada@dojo.dev: Hello",
  );
});
