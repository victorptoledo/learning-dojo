import assert from "node:assert/strict";
import { createHash } from "node:crypto";
import { DatabaseSync } from "node:sqlite";
import { beforeEach, test } from "node:test";
import { ApiKeys, createSchema } from "../keys.ts";

let db: DatabaseSync;
let keys: ApiKeys;

beforeEach(() => {
  db = new DatabaseSync(":memory:");
  createSchema(db);
  keys = new ApiKeys(db);
});

const split = (key: string) => key.split("_") as [string, string, string];

test("two keys are never the same", () => {
  assert.notEqual(keys.issue("a"), keys.issue("a"));
});

test("the database holds only the hash of the secret", () => {
  const [, id, secret] = split(keys.issue("billing"));
  const row = db.prepare("SELECT * FROM api_keys").get()!;
  assert.equal(row["id"], id);
  assert.deepEqual(Buffer.from(row["secret_hash"] as Uint8Array), createHash("sha256").update(secret).digest());
  assert.ok(!Object.values(row).some((value) => String(value).includes(secret)));
});

test("a wrong secret or id is refused", () => {
  const [, id, secret] = split(keys.issue("billing"));
  const [, otherId, otherSecret] = split(keys.issue("search"));
  assert.equal(keys.check(`dojo_${id}_${otherSecret}`), null);
  assert.equal(keys.check(`dojo_${otherId}_${secret}`), null);
  assert.equal(keys.check(`dojo_${"0".repeat(16)}_${secret}`), null);
});

test("a malformed key is refused without an error", () => {
  const key = keys.issue("billing");
  for (const bad of ["", "dojo_", "dojo_1_2", key.slice(1), `${key}0`, key.slice(0, -1), `${key}_x`, "' OR 1=1 --"]) {
    assert.equal(keys.check(bad), null, bad);
  }
});

test("a revoked key stops working, the others go on", () => {
  const first = keys.issue("billing");
  const second = keys.issue("billing");
  assert.equal(keys.revoke(first), true);
  assert.equal(keys.check(first), null);
  assert.equal(keys.check(second), "billing");
  assert.equal(keys.revoke(first), false);
});

test("the id alone cannot revoke a key", () => {
  const key = keys.issue("billing");
  const [, id] = split(key);
  assert.equal(keys.revoke(`dojo_${id}_${"0".repeat(64)}`), false);
  assert.equal(keys.check(key), "billing");
});

test("list shows the live ids of one owner", () => {
  const made = [keys.issue("o'neil"), keys.issue("o'neil"), keys.issue("o'neil")];
  keys.issue("search");
  keys.revoke(made[0]!);
  assert.deepEqual(keys.list("o'neil"), [split(made[1]!)[1], split(made[2]!)[1]].sort());
  assert.deepEqual(keys.list("nobody"), []);
});
