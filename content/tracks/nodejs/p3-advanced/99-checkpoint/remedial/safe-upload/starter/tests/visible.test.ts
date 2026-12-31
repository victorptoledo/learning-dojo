import assert from "node:assert/strict";
import { test } from "node:test";
import { safeName, UploadError } from "../upload.ts";

test("keeps the last part of a path", () => {
  assert.equal(safeName("C:\\Users\\ana\\My report.pdf"), "My report.pdf");
  assert.throws(() => safeName("../.."), UploadError);
});
