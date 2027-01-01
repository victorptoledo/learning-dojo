import assert from "node:assert/strict";
import { test } from "node:test";
import type { Line } from "../cart.ts";
import { total } from "../pricing.ts";

const line = (unitCents: number, quantity = 1): Line => ({ sku: "lamp", unitCents, quantity });

test("a small order pays shipping", () => {
  assert.equal(total([{ sku: "mug", unitCents: 1_000, quantity: 1 }], null, "STANDARD"), 1_499);
});

test("shipping is added only below 3000", () => {
  assert.equal(total([line(2_999)], null, "STANDARD"), 2_999 + 499);
  assert.equal(total([line(3_000)], null, "STANDARD"), 3_000);
});

test("quantities must be between 1 and 100", () => {
  assert.throws(() => total([line(100, 0)], null, "STANDARD"), RangeError);
  assert.throws(() => total([line(100, 101)], null, "STANDARD"), RangeError);
  assert.equal(total([line(100, 100)], null, "STANDARD"), 9_000);
});

test("an empty cart is refused", () => {
  assert.throws(() => total([], null, "STANDARD"), RangeError);
});

test("ten units get the bulk discount, and nine do not", () => {
  assert.equal(total([line(1_000, 9)], null, "STANDARD"), 9_000);
  assert.equal(total([line(1_000, 10)], null, "STANDARD"), 9_000);
});

test("the bulk discount rounds the line, and not each unit", () => {
  // 10 x 15 = 150, 10 % off = 135 (per unit it would be 13 x 10 = 130), plus shipping.
  assert.equal(total([line(15, 10)], null, "STANDARD"), 135 + 499);
});

test("the coupon needs a subtotal of at least 5000", () => {
  assert.equal(total([line(4_999)], "SAVE5", "STANDARD"), 4_999);
  assert.equal(total([line(5_000)], "SAVE5", "STANDARD"), 4_500);
});

test("unknown coupons are refused", () => {
  assert.throws(() => total([line(5_000)], "FREE", "STANDARD"), RangeError);
});

test("gold comes after the coupon", () => {
  // 5 200 - 500 = 4 700, then 5 % off = 4 465; gold first would give 4 940 and no coupon.
  assert.equal(total([line(5_200)], "SAVE5", "GOLD"), 4_465);
});

test("gold rounds down", () => {
  // 3 010 x 0.95 = 2 859.5, so 2 859: below 3 000, and shipping is added.
  assert.equal(total([line(3_010)], null, "GOLD"), 2_859 + 499);
});
