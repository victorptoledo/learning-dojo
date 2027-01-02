import assert from "node:assert/strict";
import { test } from "node:test";
import { decodeF32, decodeTwos, encodeTwos, utf8Encode } from "../bits.ts";

test("minus five in eight bits", () => {
  assert.equal(encodeTwos(-5n, 8), "11111011");
  assert.equal(decodeTwos("1111_1011"), -5n);
});

test("pi as a float", () => {
  const pi = decodeF32(0x40490fdb);
  assert.deepEqual([pi.sign, pi.biasedExponent, pi.exponent, pi.kind], [0, 128, 1, "normal"]);
  assert.ok(Math.abs(pi.value - 3.1415927) < 1e-6);
});

test("the euro sign takes three bytes", () => {
  assert.deepEqual(utf8Encode(0x20ac), Uint8Array.of(0xe2, 0x82, 0xac));
});
