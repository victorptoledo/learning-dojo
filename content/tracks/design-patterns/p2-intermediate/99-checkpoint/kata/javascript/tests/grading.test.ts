import assert from "node:assert/strict";
import { test } from "node:test";
import { AuditLog, SalesTeamMail } from "../outbox.ts";
import { bulkDiscount, expressShipping, type PricingStep, standard, tax, vipDiscount } from "../pricingSteps.ts";
import { adjusted, type Quote } from "../quote.ts";
import { QuoteEngine } from "../quoteEngine.ts";
import { quoteRequest } from "../quoteRequest.ts";
import { QuoteService } from "../quoteService.ts";
import { code, rawSource } from "./support.ts";

const desk = (changes: Partial<Parameters<typeof quoteRequest>[0]> = {}) =>
  quoteRequest({ customer: "cy", product: "desk", unitCents: 10_000, ...changes });

test("the request is named, has defaults and validates", () => {
  const request = quoteRequest({ customer: "ana", product: "pen" });
  assert.deepEqual(request, { customer: "ana", product: "pen", quantity: 1, unitCents: 0, vip: false, coupon: null, express: false });
  assert.ok(Object.isFrozen(request), "a request should be frozen");
  assert.throws(() => quoteRequest({ customer: " ", product: "pen" }), { name: "RangeError", message: "customer is required" });
  assert.throws(() => desk({ quantity: 0 }), RangeError);
  assert.throws(() => desk({ unitCents: -1 }), RangeError);
  assert.throws(() => quoteRequest({ customer: "a", product: "" }), RangeError);
});

test("the standard steps price like before", () => {
  const engine = new QuoteEngine(standard());
  const quote = engine.quote(desk({ quantity: 12, vip: true, coupon: "SAVE5" }));
  // 120000 -5% = 114000, -10% = 102600, -500 = 102100, +23% = 125583
  assert.equal(quote.cents, 125_583);
  assert.deepEqual(quote.adjustments, ["bulk -5%", "vip -10%", "coupon SAVE5", "tax 23%"]);
  assert.deepEqual(engine.quote(quoteRequest({ customer: "ana", product: "free sample" })), { customer: "ana", cents: 0, adjustments: ["tax 23%"] });
  const tiny = engine.quote(quoteRequest({ customer: "b", product: "x", unitCents: 300, coupon: "SAVE5" }));
  assert.equal(tiny.cents, 0, "a coupon never makes the price negative");
});

test("each step works alone", () => {
  const request = desk({ quantity: 10, express: true });
  const start: Quote = { customer: "cy", cents: 100_000, adjustments: [] };
  assert.equal(bulkDiscount(request, start).cents, 95_000);
  assert.equal(vipDiscount(request, start), start, "a step that does not apply returns the quote unchanged");
  assert.equal(expressShipping(request, start).cents, 101_500);
  assert.equal(tax(request, start).cents, 123_000);
});

test("new steps plug in anywhere in the chain", () => {
  const halfPrice: PricingStep = (_request, quote) => adjusted(quote, Math.floor(quote.cents / 2), "black friday -50%");
  const steps = [...standard()];
  steps.splice(steps.length - 1, 0, halfPrice);
  const quote = new QuoteEngine(steps).quote(desk({ quantity: 2 }));
  assert.equal(quote.cents, 12_300);
  assert.deepEqual(quote.adjustments, ["black friday -50%", "tax 23%"]);
  assert.equal(new QuoteEngine([]).quote(desk({ quantity: 2 })).cents, 20_000);
});

test("listeners hear every quote until they unsubscribe", () => {
  const engine = new QuoteEngine(standard());
  const heard: string[] = [];
  {
    using subscription = engine.subscribe((request, quote) => heard.push(`${request.product}=${quote.cents}`));
    engine.quote(desk());
    assert.ok(subscription);
  }
  engine.quote(desk());
  assert.deepEqual(heard, ["desk=12300"]);
  engine.subscribe(() => heard.push("again")).close();
  engine.quote(desk());
  assert.deepEqual(heard, ["desk=12300"]);
});

test("a failing listener breaks neither the quote nor the others", () => {
  const engine = new QuoteEngine(standard());
  const heard: number[] = [];
  engine.subscribe(() => {
    throw new Error("mail server down");
  });
  engine.subscribe((_request, quote) => heard.push(quote.cents));
  assert.equal(engine.quote(desk()).cents, 12_300);
  assert.deepEqual(heard, [12_300]);
  assert.equal(engine.failedNotifications(), 1);
});

test("the old service still audits and mails", () => {
  const audit = new AuditLog();
  const mail = new SalesTeamMail();
  const service = new QuoteService(audit, mail);
  service.quote("dee", "sofa", 1, 90_000, false, null, false);
  service.quote("eve", "lamp", 1, 1_000, false, "SAVE5", false);
  assert.deepEqual(audit.entries(), ["dee sofa x1 = 110700", "eve lamp x1 = 615"]);
  assert.deepEqual(mail.outbox(), ["Big quote for dee: 110700"]);
});

test("structure: the engine knows no rule and no listener", () => {
  const engine = code("quoteEngine.ts");
  for (const forbidden of [/vip/i, /express/i, /coupon/i, /AuditLog/, /SalesTeamMail/, /audit/i, /mail/i, /100_?000/, /\b23\b/]) {
    assert.doesNotMatch(engine, forbidden, `QuoteEngine should only run steps and notify listeners; found ${forbidden.source}`);
  }
  assert.ok(!rawSource("quoteEngine.ts").includes("SAVE5"), "QuoteEngine should not know the coupon");
});
