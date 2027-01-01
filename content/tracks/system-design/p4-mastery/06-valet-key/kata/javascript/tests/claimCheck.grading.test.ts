import assert from "node:assert/strict";
import { test } from "node:test";
import { createHash } from "node:crypto";
import { InMemoryBlobStore } from "../blobStore.ts";
import { ClaimCheck } from "../claimCheck.ts";

const bytes = (text: string) => new TextEncoder().encode(text);

function setup() {
  const store = new InMemoryBlobStore();
  return { store, claims: new ClaimCheck(store, 8) };
}

test("up to the limit the payload travels inline and the store is not touched", async () => {
  const { store, claims } = setup();
  const envelope = await claims.wrap(bytes("12345678"));
  assert.deepEqual(envelope, { inline: bytes("12345678") });
  assert.deepEqual(await claims.unwrap(envelope), bytes("12345678"));
  assert.equal(store.puts, 0);
});

test("the claim is the content hash", async () => {
  const { claims } = setup();
  const envelope = await claims.wrap(bytes("123456789"));
  const hash = createHash("sha256").update("123456789").digest("hex");
  assert.deepEqual(envelope, { claim: `sha256:${hash}` });
  assert.deepEqual(await claims.unwrap(envelope), bytes("123456789"));
});

test("the same payload is stored once", async () => {
  const { store, claims } = setup();
  const first = await claims.wrap(bytes("a large payload"));
  assert.deepEqual(await claims.wrap(bytes("a large payload")), first);
  assert.equal(store.puts, 1);
  await claims.wrap(bytes("another large payload"));
  assert.equal(store.puts, 2);
});

test("neither side shares its arrays with the caller", async () => {
  const { claims } = setup();
  const small = bytes("tiny");
  const envelope = await claims.wrap(small);
  small[0] = 0;
  const out = await claims.unwrap(envelope);
  assert.deepEqual(out, bytes("tiny"));
  out[0] = 0;
  assert.deepEqual(await claims.unwrap(envelope), bytes("tiny"));
});

test("a missing or corrupted blob is an error naming the claim", async () => {
  const { store, claims } = setup();
  const envelope = await claims.wrap(bytes("a large payload"));
  assert.ok("claim" in envelope);
  store.blobs.set(envelope.claim, bytes("something else"));
  await assert.rejects(claims.unwrap(envelope), { message: new RegExp(envelope.claim) });
  await assert.rejects(claims.unwrap({ claim: "sha256:00" }), { message: /sha256:00/ });
});

test("the limit must not be negative", () => {
  assert.throws(() => new ClaimCheck(new InMemoryBlobStore(), -1), RangeError);
});
