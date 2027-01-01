import assert from "node:assert/strict";
import { test } from "node:test";
import { PriceEngine } from "../legacy/priceEngine.ts";
import type { Category, Pricing } from "../shop/pricing/api.ts";
import { LegacyPricing } from "../shop/pricing/legacy.ts";
import { ModernPricing } from "../shop/pricing/modern.ts";

const CATEGORIES = { books: "BK", electronics: "EL", grocery: "GR" } as const;
const UNITS = [0, 1, 7, 99, 333, 999, 1000, 1001, 4999, 12345];
const QUANTITIES = [1, 2, 3, 4, 9, 10, 11, 25];
const engine = new PriceEngine();

function agreesWithTheEngine(pricing: Pricing): void {
  for (const category of ["books", "electronics", "grocery"] as const) {
    for (const unitPriceCents of UNITS) {
      for (const quantity of QUANTITIES) {
        for (const member of [false, true]) {
          const request = { category, unitPriceCents, quantity, member };
          const expected = engine.calc(CATEGORIES[category], unitPriceCents, quantity, member ? "M" : "G");
          assert.equal(pricing.priceCents(request), expected, JSON.stringify(request));
        }
      }
    }
  }
}

test("the legacy adapter translates every category and customer", () => {
  agreesWithTheEngine(new LegacyPricing(engine));
});

test("the modern pricing gives the same price as the engine, to the cent", () => {
  agreesWithTheEngine(new ModernPricing());
});

test("some known prices", () => {
  const price = (category: Category, unitPriceCents: number, quantity: number, member: boolean) =>
    new ModernPricing().priceCents({ category, unitPriceCents, quantity, member });
  assert.equal(price("books", 1000, 10, false), 9000, "10 books: 10% off");
  assert.equal(price("books", 950, 10, true), 8122, "member 5% off, then 10% off, rounding down after each step");
  assert.equal(price("electronics", 333, 3, false), 969 + 450, "3% off from three items, then the eco fee per item");
  assert.equal(price("grocery", 999, 1, true), 1169, "the handling fee comes before the member discount");
  assert.equal(price("grocery", 1000, 1, false), 1000, "no fee from 1000 cents");
});

test("the modern pricing refuses bad lines like the engine", () => {
  const modern = new ModernPricing();
  for (const [unitPriceCents, quantity] of [
    [100, 0],
    [-1, 1],
  ] as const) {
    assert.throws(() => modern.priceCents({ category: "grocery", unitPriceCents, quantity, member: false }), RangeError);
  }
});
