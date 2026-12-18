import assert from "node:assert/strict";
import { test } from "node:test";
import { Accounts, hashPassword, verifyPassword } from "../accounts.ts";
import { openDb } from "../schema.ts";

test("a hashed password verifies", () => {
  const stored = hashPassword("correct horse battery");
  assert.ok(stored.startsWith("scrypt$"));
  assert.equal(verifyPassword("correct horse battery", stored), true);
});

test("register, login and authenticate", () => {
  const accounts = new Accounts(openDb());
  const id = accounts.register("ana@example.com", "correct horse battery");
  const token = accounts.login("ana@example.com", "correct horse battery");
  assert.equal(accounts.authenticate(token)?.id, id);
});
