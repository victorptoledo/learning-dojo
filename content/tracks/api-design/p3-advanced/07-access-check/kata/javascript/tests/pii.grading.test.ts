import assert from "node:assert/strict";
import { test } from "node:test";
import { type PiiKind, redact } from "../pii.ts";

const classes: Record<string, PiiKind> = { email: "EMAIL", phone: "PHONE", name: "NAME", taxId: "SECRET" };
const record = {
  id: 42,
  name: "Ana Souza",
  email: "ana.souza@example.com",
  phone: "+55 (11) 98765-4321",
  taxId: "123.456.789-09",
  plan: "pro",
};

test("without the scope, fields are masked and secrets removed", () => {
  assert.deepEqual(Object.entries(redact(record, classes, ["orders:read"])), [
    ["id", 42],
    ["name", "A."],
    ["email", "a***@example.com"],
    ["phone", "***4321"],
    ["plan", "pro"],
  ]);
});

test("with pii:read everything is returned, in a new object", () => {
  const redacted = redact(record, classes, ["pii:read"]);
  assert.deepEqual(redacted, record);
  assert.notEqual(redacted, record);
});

test("the input is never changed, and null stays null", () => {
  const input = { ...record, email: null };
  const redacted = redact(input, classes, []);
  assert.deepEqual(input, { ...record, email: null });
  assert.equal(redacted["email"], null);
});

test("odd values are fully masked", () => {
  assert.deepEqual(redact({ email: "not-an-email", phone: "12" }, classes, []), { email: "***", phone: "***" });
});
