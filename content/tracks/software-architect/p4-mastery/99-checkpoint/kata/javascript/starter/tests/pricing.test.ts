import assert from "node:assert/strict";
import { test } from "node:test";
import { PriceEngine } from "../legacy/priceEngine.ts";
import { LegacyPricing } from "../shop/pricing/legacy.ts";
import { ModernPricing } from "../shop/pricing/modern.ts";
import { StranglerPricing } from "../shop/pricing/strangler.ts";

test("modern agrees with legacy on a few lines", () => {
  const legacy = new LegacyPricing(new PriceEngine());
  const modern = new ModernPricing();
  for (const category of ["books", "electronics", "grocery"] as const) {
    for (const quantity of [1, 3, 10]) {
      const request = { category, unitPriceCents: 333, quantity, member: true };
      assert.equal(modern.priceCents(request), legacy.priceCents(request), `${quantity} x ${category}`);
    }
  }
});

test("a shadow run answers with legacy and logs differences", () => {
  const pricing = new StranglerPricing(new LegacyPricing(new PriceEngine()), { priceCents: () => 1 });
  pricing.route("books", "shadow");
  const request = { category: "books", unitPriceCents: 1000, quantity: 1, member: false } as const;
  assert.equal(pricing.priceCents(request), 1000);
  assert.deepEqual(
    pricing.mismatches.map(({ legacyCents }) => legacyCents),
    [1000],
  );
});
