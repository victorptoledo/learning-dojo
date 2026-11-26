// Characterisation tests: they pin today's behaviour of Dispatcher, so they pass before and
// after the refactoring. Keep them green after every small step.
import assert from "node:assert/strict";
import { test } from "node:test";
import { Dispatcher } from "../dispatcher.ts";

test("email goes out at any hour for free", () => {
  const dispatcher = new Dispatcher();
  assert.equal(dispatcher.send("email", "ana", "Your invoice is ready", 23), true);
  assert.deepEqual(dispatcher.sent(), ["EMAIL ana: Your invoice is ready"]);
  assert.equal(dispatcher.costCents(), 0);
});

test("sms and push wait for the morning", () => {
  const dispatcher = new Dispatcher();
  assert.equal(dispatcher.send("sms", "bo", "Code 1234", 23), false);
  assert.equal(dispatcher.send("push", "bo", "New message", 6), false);
  assert.deepEqual(dispatcher.held(), ["SMS bo: Code 1234", "PUSH bo: New message"]);
  assert.equal(dispatcher.releaseHeld(5), 0);
  assert.equal(dispatcher.releaseHeld(9), 2);
  assert.deepEqual(dispatcher.sent(), ["SMS bo: Code 1234", "PUSH bo: New message"]);
  assert.equal(dispatcher.costCents(), 6);
});

test("unknown channels are refused", () => {
  assert.throws(() => new Dispatcher().send("fax", "cy", "hi", 10), { name: "RangeError", message: "unknown channel: fax" });
});
