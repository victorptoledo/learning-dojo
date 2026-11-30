// Characterisation tests: they pin today's behaviour of QuoteService, so they pass before and
// after the refactoring. Keep them green while you move the code.
import assert from "node:assert/strict";
import { test } from "node:test";
import { AuditLog, SalesTeamMail } from "../outbox.ts";
import { QuoteService } from "../quoteService.ts";

function service() {
  const audit = new AuditLog();
  const mail = new SalesTeamMail();
  return { service: new QuoteService(audit, mail), audit, mail };
}

test("a plain quote only pays tax", () => {
  const { service: quotes, audit, mail } = service();
  const quote = quotes.quote("ana", "chair", 2, 5000, false, null, false);
  assert.equal(quote.cents, 12_300);
  assert.deepEqual(quote.adjustments, ["tax 23%"]);
  assert.deepEqual(audit.entries(), ["ana chair x2 = 12300"]);
  assert.deepEqual(mail.outbox(), []);
});

test("every rule applies in order", () => {
  const { service: quotes, mail } = service();
  const quote = quotes.quote("bo", "desk", 10, 10_000, true, "SAVE5", true);
  // 100000 -5% = 95000, -10% = 85500, -500 = 85000, +1500 = 86500, +23% = 106395
  assert.equal(quote.cents, 106_395);
  assert.deepEqual(quote.adjustments, ["bulk -5%", "vip -10%", "coupon SAVE5", "express +15.00", "tax 23%"]);
  assert.deepEqual(mail.outbox(), ["Big quote for bo: 106395"]);
});

test("bad requests are refused", () => {
  const { service: quotes } = service();
  assert.throws(() => quotes.quote(" ", "desk", 1, 100, false, null, false), RangeError);
  assert.throws(() => quotes.quote("ana", "desk", 0, 100, false, null, false), RangeError);
});
