import assert from "node:assert/strict";
import { test } from "node:test";
import { costInCents, parseNotice, preview } from "../notices.ts";

const sms = (length: number) =>
  ({ kind: "sms", phone: "+351 900", text: "x".repeat(length) }) as const;

test("preview of an sms and a push", () => {
  assert.equal(preview({ kind: "sms", phone: "+351 900", text: "Hi" }), "SMS to +351 900: Hi");
  assert.equal(preview({ kind: "push", text: "Hi", badge: 3 }), "Push: Hi (3)");
});

test("an email and a push have a fixed cost", () => {
  assert.equal(costInCents({ kind: "email", to: "a", subject: "x".repeat(500) }), 1);
  assert.equal(costInCents({ kind: "push", text: "Hi", badge: 0 }), 0);
});

test("an sms costs 5 per started block of 160 characters", () => {
  assert.equal(costInCents(sms(0)), 5);
  assert.equal(costInCents(sms(160)), 5);
  assert.equal(costInCents(sms(161)), 10);
  assert.equal(costInCents(sms(320)), 10);
});

test("parseNotice accepts each kind", () => {
  for (const notice of [
    { kind: "email", to: "ada@dojo.dev", subject: "Hello" },
    { kind: "sms", phone: "+351 900", text: "Hi" },
    { kind: "push", text: "Hi", badge: 0 },
  ]) {
    assert.deepEqual(parseNotice(JSON.parse(JSON.stringify(notice))), notice);
  }
});

test("parseNotice keeps only the fields of the kind", () => {
  assert.deepEqual(parseNotice({ kind: "push", text: "Hi", badge: 3, phone: "1", color: "red" }), {
    kind: "push",
    text: "Hi",
    badge: 3,
  });
});

test("parseNotice rejects what is not an object or has an unknown kind", () => {
  for (const input of [null, undefined, 7, "push", [], {}, { kind: "fax", text: "Hi" }]) {
    assert.equal(parseNotice(input), null, JSON.stringify(input));
  }
});

test("parseNotice rejects missing, empty and wrong-typed fields", () => {
  for (const input of [
    { kind: "email", to: "ada@dojo.dev" },
    { kind: "email", to: "", subject: "Hello" },
    { kind: "sms", phone: 900, text: "Hi" },
    { kind: "push", text: "Hi", badge: "3" },
    { kind: "push", text: "Hi", badge: -1 },
    { kind: "push", text: "Hi", badge: 1.5 },
    { kind: "push", text: "Hi", badge: Number.NaN },
  ]) {
    assert.equal(parseNotice(input), null, JSON.stringify(input));
  }
});
