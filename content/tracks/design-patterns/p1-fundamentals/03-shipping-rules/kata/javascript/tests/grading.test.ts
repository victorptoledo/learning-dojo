import assert from "node:assert/strict";
import { test } from "node:test";
import { parcel, type Parcel } from "../parcel.ts";
import { ShippingCalculator } from "../shippingCalculator.ts";
import type { ShippingRule } from "../shippingRule.ts";
import { builtIn, express, freight, pickup, standard } from "../shippingRules.ts";
import { classBody, code } from "./support.ts";

const LIGHT_PT = parcel(1500, "PT");
const HEAVY_ES = parcel(3200, "ES", true);
const FREIGHT = parcel(45_000, "DE");

test("prices do not change", () => {
  const calculator = new ShippingCalculator();
  assert.equal(calculator.quoteCents("standard", LIGHT_PT), 499);
  assert.equal(calculator.quoteCents("standard", HEAVY_ES), 499 + 300 + 700 + 300);
  assert.equal(calculator.quoteCents("standard", parcel(2000, "PT")), 499);
  assert.equal(calculator.quoteCents("standard", parcel(2001, "PT")), 499 + 150);
  assert.equal(calculator.quoteCents("express", HEAVY_ES), (1299 + 4 * 250) * 2 + 300);
  assert.equal(calculator.quoteCents("pickup", LIGHT_PT), 199);
  assert.equal(calculator.quoteCents("freight", FREIGHT), 4500 + 45 * 80);
  assert.throws(() => calculator.quoteCents("pickup", HEAVY_ES), RangeError);
  assert.throws(() => calculator.quoteCents("freight", LIGHT_PT), RangeError);
  assert.throws(() => calculator.quoteCents(null, LIGHT_PT), {
    name: "RangeError",
    message: "unknown shipping method: null",
  });
});

test("every built-in rule works on its own", () => {
  assert.equal(standard(parcel(500, "FR")), 499 + 700);
  assert.equal(express(parcel(1000, "PT")), 1299 + 250);
  assert.equal(pickup(LIGHT_PT), 199);
  assert.equal(freight(parcel(30_000, "PT")), 4500 + 30 * 80);
  assert.deepEqual(new Set(builtIn().keys()), new Set(["standard", "express", "pickup", "freight"]));
});

test("structure: a shipping rule is a function of a parcel", () => {
  assert.match(
    code("shippingRule.ts"),
    /type\s+ShippingRule\s*=\s*\(\s*\w+\s*:\s*Parcel\s*\)\s*=>\s*number/,
    "shippingRule.ts should declare `type ShippingRule = (parcel: Parcel) => number`",
  );
  for (const [name, rule] of builtIn()) {
    assert.equal(typeof rule, "function", `the ${name} rule should be a function`);
    assert.equal(rule.length, 1, `the ${name} rule takes one parcel`);
  }
});

test("a new method is added without touching the calculator", () => {
  const drone: ShippingRule = (p: Parcel) => (p.grams <= 2000 ? 999 : Number.MAX_SAFE_INTEGER);
  const calculator = new ShippingCalculator(new Map([["drone", drone], ["standard", standard]]));
  assert.equal(calculator.quoteCents("drone", LIGHT_PT), 999);
  assert.deepEqual(calculator.methods(), ["drone", "standard"]);
  assert.throws(() => calculator.quoteCents("express", LIGHT_PT), RangeError);
});

test("the calculator keeps its own copy of the rules", () => {
  const rules = new Map<string, ShippingRule>([["standard", standard]]);
  const calculator = new ShippingCalculator(rules);
  rules.set("bike", () => 350);
  assert.deepEqual(calculator.methods(), ["standard"]);
});

test("with returns a new calculator and leaves the old one alone", () => {
  const base = new ShippingCalculator();
  const more = base.with("bike", () => 350);
  assert.equal(more.quoteCents("bike", LIGHT_PT), 350);
  assert.deepEqual(more.methods(), ["bike", "express", "freight", "pickup", "standard"]);
  assert.ok(!base.methods().includes("bike"));
  assert.throws(() => base.quoteCents("bike", LIGHT_PT), RangeError);
});

test("cheapest skips methods that refuse the parcel", () => {
  const calculator = new ShippingCalculator();
  assert.equal(calculator.cheapest(LIGHT_PT), "pickup");
  assert.equal(calculator.cheapest(HEAVY_ES), "standard");
  assert.equal(calculator.cheapest(FREIGHT), "standard");
  const picky = new ShippingCalculator(new Map([["pickup", pickup]]));
  assert.throws(() => picky.cheapest(HEAVY_ES), RangeError);
  const tie = new ShippingCalculator(new Map<string, ShippingRule>([["b", () => 100], ["a", () => 100]]));
  assert.equal(tie.cheapest(LIGHT_PT), "a", "ties go to the method name that sorts first");
});

test("structure: the calculator has no branch per method", () => {
  const body = classBody(code("shippingCalculator.ts"), "ShippingCalculator");
  assert.doesNotMatch(body, /\bswitch\s*\(/, "ShippingCalculator should look rules up, not switch on method names");
  assert.doesNotMatch(
    body,
    /[!=]==?\s*(""|''|\w*[mM]ethod\b)|\b\w*[mM]ethod\s*[!=]==?/,
    "ShippingCalculator should look rules up, not compare method names",
  );
  const held = Object.values(new ShippingCalculator());
  assert.ok(
    held.length === 1 && held[0] instanceof Map,
    "ShippingCalculator should hold only its Map of rules",
  );
});
