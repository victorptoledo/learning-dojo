import assert from "node:assert/strict";
import { test } from "node:test";
import type { Category, PriceRequest, Pricing } from "../shop/pricing/api.ts";
import { type Mismatch, StranglerPricing } from "../shop/pricing/strangler.ts";

const REFUSED = { message: "books needs a clean shadow run first" };

/** A pricing that remembers what it was asked. */
class Fake implements Pricing {
  readonly asked: PriceRequest[] = [];
  readonly #answer: (request: PriceRequest) => number;

  constructor(answer = (request: PriceRequest) => request.unitPriceCents * request.quantity) {
    this.#answer = answer;
  }

  priceCents(request: PriceRequest): number {
    this.asked.push(request);
    return this.#answer(request);
  }
}

function failing(message: string): Fake {
  return new Fake(() => {
    throw new RangeError(message);
  });
}

const one = (unitPriceCents: number, category: Category = "books") => ({ category, unitPriceCents, quantity: 1, member: false });

function ask(pricing: Pricing, units: number[], category: Category = "books"): void {
  for (const unit of units) pricing.priceCents(one(unit, category));
}

function newPricing(legacy = new Fake(), modern = new Fake()) {
  return { legacy, modern, pricing: new StranglerPricing(legacy, modern) };
}

test("every category starts on legacy, and modern is never asked", () => {
  const { legacy, modern, pricing } = newPricing();
  for (const category of ["books", "electronics", "grocery"] as const) assert.equal(pricing.mode(category), "legacy");
  assert.equal(pricing.priceCents(one(500)), 500);
  assert.equal(legacy.asked.length, 1);
  assert.deepEqual(modern.asked, []);
});

test("a shadow run asks both and answers with legacy", () => {
  const { modern, pricing } = newPricing(new Fake(), new Fake(() => 1));
  pricing.route("books", "shadow");
  assert.equal(pricing.priceCents(one(700)), 700);
  assert.deepEqual(modern.asked, [one(700)]);
  assert.deepEqual(pricing.mismatches, [{ request: one(700), legacyCents: 700, modern: "1" }]);
});

test("a matching shadow run logs nothing", () => {
  const { modern, pricing } = newPricing();
  pricing.route("books", "shadow");
  assert.equal(pricing.priceCents(one(700)), 700);
  assert.deepEqual(pricing.mismatches, []);
  assert.equal(modern.asked.length, 1);
});

test("a failing modern never fails the customer", () => {
  const { pricing } = newPricing(new Fake(), failing("rule missing"));
  pricing.route("grocery", "shadow");
  assert.equal(pricing.priceCents(one(500, "grocery")), 500);
  assert.deepEqual(pricing.mismatches, [
    { request: one(500, "grocery"), legacyCents: 500, modern: "error: rule missing" },
  ]);
});

test("a failing legacy still fails, and modern is not asked", () => {
  const { modern, pricing } = newPricing(failing("bad line"));
  pricing.route("books", "shadow");
  assert.throws(() => pricing.priceCents(one(1)), { message: "bad line" });
  assert.deepEqual(modern.asked, []);
  assert.deepEqual(pricing.mismatches, []);
});

test("routes are per category", () => {
  const { modern, pricing } = newPricing();
  pricing.route("electronics", "shadow");
  pricing.priceCents(one(10));
  assert.deepEqual(modern.asked, [], "books are still legacy only");
  assert.equal(pricing.mode("books"), "legacy");
  assert.equal(pricing.mode("electronics"), "shadow");
});

test("cutting over needs three clean comparisons", () => {
  const { pricing } = newPricing();
  assert.throws(() => pricing.route("books", "modern"), REFUSED);
  pricing.route("books", "shadow");
  ask(pricing, [1, 2]);
  assert.throws(() => pricing.route("books", "modern"), REFUSED);
  assert.equal(pricing.mode("books"), "shadow", "a refused cut-over changes nothing");
  ask(pricing, [3]);
  pricing.route("books", "modern");
  assert.equal(pricing.mode("books"), "modern");
});

test("the comparisons of other categories do not count", () => {
  const { pricing } = newPricing();
  pricing.route("books", "shadow");
  pricing.route("grocery", "shadow");
  ask(pricing, [1, 2, 3, 4, 5], "grocery");
  assert.throws(() => pricing.route("books", "modern"), REFUSED);
});

test("a mismatch blocks the cut-over until a new shadow run", () => {
  const flaky = new Fake(({ unitPriceCents }) => (unitPriceCents === 101 ? 0 : unitPriceCents));
  const { pricing } = newPricing(new Fake(), flaky);
  pricing.route("books", "shadow");
  ask(pricing, [100, 101, 102, 103, 104, 105]);
  assert.throws(() => pricing.route("books", "modern"), REFUSED);
  pricing.route("books", "shadow");
  ask(pricing, [102, 103, 104]);
  assert.throws(() => pricing.route("books", "modern"), REFUSED, "staying in shadow does not forget the mismatch");
  pricing.route("books", "legacy");
  pricing.route("books", "shadow");
  ask(pricing, [102, 103, 104]);
  pricing.route("books", "modern");
  assert.equal(pricing.mismatches.length, 1, "the log keeps the history");
});

test("after the cut-over only modern answers, and rollback is always allowed", () => {
  const { legacy, pricing } = newPricing();
  pricing.route("books", "shadow");
  ask(pricing, [1, 2, 3]);
  pricing.route("books", "modern");
  assert.equal(pricing.priceCents(one(42)), 42);
  assert.equal(legacy.asked.length, 3, "legacy is not asked any more");
  pricing.route("books", "legacy");
  assert.equal(pricing.mode("books"), "legacy");
  assert.throws(() => pricing.route("books", "modern"), REFUSED, "cutting over needs a new shadow run");
});

test("the mismatch log cannot be changed from outside", () => {
  const { pricing } = newPricing(new Fake(), new Fake(() => 1));
  pricing.route("books", "shadow");
  pricing.priceCents(one(5));
  try {
    (pricing.mismatches as Mismatch[]).pop();
  } catch {
    // a frozen copy is fine too
  }
  assert.equal(pricing.mismatches.length, 1);
});
