// Characterisation tests: they pin today's prices, so they pass before and after the
// refactoring. Keep them green while you move the code.
import assert from "node:assert/strict";
import { test } from "node:test";
import { parcel } from "../parcel.ts";
import { ShippingCalculator } from "../shippingCalculator.ts";

const calculator = new ShippingCalculator();

test("standard adds per started kilo above two and abroad", () => {
  assert.equal(calculator.quoteCents("standard", parcel(1500, "PT")), 499);
  assert.equal(calculator.quoteCents("standard", parcel(3200, "ES")), 499 + 2 * 150 + 700);
});

test("express doubles abroad and fragile costs extra", () => {
  assert.equal(calculator.quoteCents("express", parcel(1200, "PT", true)), 1299 + 2 * 250 + 300);
  assert.equal(calculator.quoteCents("express", parcel(800, "FR")), (1299 + 250) * 2);
});

test("pickup and freight have limits", () => {
  assert.equal(calculator.quoteCents("pickup", parcel(9000, "PT", true)), 199);
  assert.throws(() => calculator.quoteCents("pickup", parcel(12_000, "PT")), RangeError);
  assert.equal(calculator.quoteCents("freight", parcel(30_500, "DE")), 4500 + 31 * 80);
});

test("unknown methods are refused", () => {
  assert.throws(() => calculator.quoteCents("teleport", parcel(100, "PT")), {
    name: "RangeError",
    message: "unknown shipping method: teleport",
  });
});
