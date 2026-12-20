import assert from "node:assert/strict";
import { describe, test } from "node:test";
import { Accounts, AuthError, hashPassword, verifyPassword } from "../accounts.ts";
import { openDb } from "../schema.ts";

const PASSWORD = "correct horse battery";

function setup(start = 1_000_000) {
  const db = openDb();
  let now = start;
  const accounts = new Accounts(db, { now: () => now, sessionTtlMs: 60_000 });
  return { db, accounts, advance: (ms: number) => (now += ms) };
}

function code(fn: () => unknown): string {
  try {
    fn();
  } catch (error) {
    assert.ok(error instanceof AuthError, `expected an AuthError, got ${String(error)}`);
    return error.code;
  }
  assert.fail("expected an AuthError");
}

describe("password hashing", () => {
  test("stores scrypt parameters, a salt and the hash", () => {
    const stored = hashPassword(PASSWORD);
    const parts = stored.split("$");
    assert.equal(parts.length, 6);
    assert.deepEqual(parts.slice(0, 4), ["scrypt", "16384", "8", "1"]);
    assert.equal(Buffer.from(parts[4]!, "base64").length, 16);
    assert.equal(Buffer.from(parts[5]!, "base64").length, 32);
    assert.ok(!stored.includes(PASSWORD));
  });

  test("salts every hash", () => {
    assert.notEqual(hashPassword(PASSWORD), hashPassword(PASSWORD));
  });

  test("verifies the right password only", () => {
    const stored = hashPassword(PASSWORD);
    assert.equal(verifyPassword(PASSWORD, stored), true);
    assert.equal(verifyPassword(PASSWORD + "!", stored), false);
  });

  test("malformed or tampered values never verify", () => {
    const stored = hashPassword(PASSWORD);
    const parts = stored.split("$");
    const tampered = [...parts.slice(0, 5), Buffer.alloc(32).toString("base64")].join("$");
    for (const bad of ["", PASSWORD, "bcrypt$1$2$3$4$5", tampered, parts.slice(0, 5).join("$"), stored.replace("16384", "abc")]) {
      assert.equal(verifyPassword(PASSWORD, bad), false, `should not verify against: ${bad}`);
    }
  });
});

describe("Accounts", () => {
  test("register normalises the e-mail and never stores the password", () => {
    const { db, accounts } = setup();
    const id = accounts.register("  Ana@Example.COM ", PASSWORD);
    const row = db.prepare("SELECT email, password_hash FROM users WHERE id = ?").get(id) as {
      email: string;
      password_hash: string;
    };
    assert.equal(row.email, "ana@example.com");
    assert.ok(verifyPassword(PASSWORD, row.password_hash));
  });

  test("register rejects bad input and duplicates with codes", () => {
    const { accounts } = setup();
    assert.equal(code(() => accounts.register("not-an-email", PASSWORD)), "invalid-email");
    assert.equal(code(() => accounts.register("a@b.c", "short")), "weak-password");
    accounts.register("a@b.c", PASSWORD);
    assert.equal(code(() => accounts.register("A@B.C", PASSWORD)), "email-taken");
  });

  test("login gives a random token whose hash, not the token, is stored", () => {
    const { db, accounts } = setup();
    const id = accounts.register("ana@example.com", PASSWORD);
    const token = accounts.login("ANA@example.com", PASSWORD);
    assert.ok(Buffer.from(token, "base64url").length >= 32, "a token needs at least 32 random bytes");
    assert.notEqual(accounts.login("ana@example.com", PASSWORD), token);
    const stored = db.prepare("SELECT token_hash FROM sessions").all() as { token_hash: string }[];
    assert.equal(stored.length, 2);
    assert.ok(stored.every((row) => row.token_hash !== token && !row.token_hash.includes(token)));
    assert.deepEqual(accounts.authenticate(token), { id, email: "ana@example.com" });
  });

  test("wrong password and unknown e-mail fail the same way", () => {
    const { accounts } = setup();
    accounts.register("ana@example.com", PASSWORD);
    assert.equal(code(() => accounts.login("ana@example.com", "wrong password!")), "invalid-credentials");
    assert.equal(code(() => accounts.login("bob@example.com", PASSWORD)), "invalid-credentials");
  });

  test("values are bound as parameters, not pasted into SQL", () => {
    const { accounts } = setup();
    accounts.register("ana@example.com", PASSWORD);
    assert.equal(code(() => accounts.login("x' OR '1'='1", PASSWORD)), "invalid-credentials");
    const id = accounts.register("o'brien@example.com", PASSWORD);
    assert.equal(accounts.authenticate(accounts.login("o'brien@example.com", PASSWORD))?.id, id);
  });

  test("sessions expire and are deleted", () => {
    const { db, accounts, advance } = setup();
    accounts.register("ana@example.com", PASSWORD);
    const token = accounts.login("ana@example.com", PASSWORD);
    advance(59_999);
    assert.ok(accounts.authenticate(token));
    advance(1);
    assert.equal(accounts.authenticate(token), null);
    assert.equal((db.prepare("SELECT count(*) AS n FROM sessions").get() as { n: number }).n, 0);
  });

  test("unknown tokens and logout", () => {
    const { accounts } = setup();
    accounts.register("ana@example.com", PASSWORD);
    const token = accounts.login("ana@example.com", PASSWORD);
    assert.equal(accounts.authenticate("forged"), null);
    accounts.logout(token);
    assert.equal(accounts.authenticate(token), null);
  });

  test("changing the password ends every session of that user only", () => {
    const { accounts } = setup();
    const ana = accounts.register("ana@example.com", PASSWORD);
    accounts.register("bob@example.com", PASSWORD);
    const phone = accounts.login("ana@example.com", PASSWORD);
    const laptop = accounts.login("ana@example.com", PASSWORD);
    const bob = accounts.login("bob@example.com", PASSWORD);
    assert.equal(code(() => accounts.changePassword(ana, "wrong password!", "a brand new secret")), "invalid-credentials");
    assert.ok(accounts.authenticate(phone), "a failed change must not end sessions");
    accounts.changePassword(ana, PASSWORD, "a brand new secret");
    assert.equal(accounts.authenticate(phone), null);
    assert.equal(accounts.authenticate(laptop), null);
    assert.ok(accounts.authenticate(bob));
    assert.equal(code(() => accounts.login("ana@example.com", PASSWORD)), "invalid-credentials");
    assert.ok(accounts.login("ana@example.com", "a brand new secret"));
  });
});
