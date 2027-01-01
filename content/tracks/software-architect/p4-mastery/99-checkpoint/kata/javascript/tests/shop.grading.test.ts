import assert from "node:assert/strict";
import { test } from "node:test";
import { PriceEngine } from "../legacy/priceEngine.ts";
import { createShop } from "../shop/app.ts";
import { type CartLine, Checkout } from "../shop/checkout.ts";
import type { PriceRequest } from "../shop/pricing/api.ts";

const CATEGORIES = ["books", "electronics", "grocery"] as const;
const CART: CartLine[] = [
  { sku: "dune", category: "books", unitPriceCents: 1299, quantity: 10 },
  { sku: "cable", category: "electronics", unitPriceCents: 899, quantity: 3 },
  { sku: "tea", category: "grocery", unitPriceCents: 450, quantity: 2 },
];

function legacyTotal(customer: string): number {
  const engine = new PriceEngine();
  return engine.calc("BK", 1299, 10, customer) + engine.calc("EL", 899, 3, customer) + engine.calc("GR", 450, 2, customer);
}

test("checkout asks the port once per line, with the customer type", () => {
  const asked: PriceRequest[] = [];
  const checkout = new Checkout({ priceCents: (request) => asked.push(request) && 10 });
  assert.equal(checkout.totalCents(CART, true), 30);
  assert.deepEqual(
    asked.map(({ category, unitPriceCents, quantity, member }) => [category, unitPriceCents, quantity, member]),
    [
      ["books", 1299, 10, true],
      ["electronics", 899, 3, true],
      ["grocery", 450, 2, true],
    ],
  );
  assert.equal(checkout.totalCents([], false), 0, "an empty cart costs nothing");
});

test("the shop prices exactly as before on legacy", () => {
  const { checkout, pricing } = createShop();
  for (const category of CATEGORIES) assert.equal(pricing.mode(category), "legacy");
  assert.equal(checkout.totalCents(CART, false), legacyTotal("G"));
  assert.equal(checkout.totalCents(CART, true), legacyTotal("M"));
});

test("the shop migrates every category through a clean shadow run", () => {
  const { checkout, pricing } = createShop();
  for (const category of CATEGORIES) pricing.route(category, "shadow");
  for (const member of [true, false, true]) checkout.totalCents(CART, member);
  assert.deepEqual(pricing.mismatches, [], "the modern pricing agrees with the engine");
  for (const category of CATEGORIES) pricing.route(category, "modern");
  assert.equal(checkout.totalCents(CART, true), legacyTotal("M"));
});

test("the report still works", () => {
  assert.equal(createShop().report.guestPriceCents("GR", 450, 2), 1200);
});
