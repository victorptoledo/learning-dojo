import assert from "node:assert/strict";
import { test } from "node:test";
import { CrmClient } from "../legacy/crm.ts";
import { createRentals } from "../rentals/app.ts";
import type { ChargeRequest } from "../rentals/billing/api/charges.ts";
import { BillingService } from "../rentals/billing/internal/billingService.ts";
import { CrmCustomerDirectory } from "../rentals/booking/acl/crmCustomerDirectory.ts";
import { BookingService } from "../rentals/booking/domain/bookingService.ts";

function newCrm(): CrmClient {
  const crm = new CrmClient();
  const load = (id: string, CUST_NM: string, STAT_CD: string, CRDT_LMT: string, SEG: string) =>
    crm.load(id, { CUST_NM, STAT_CD, CRDT_LMT, SEG });
  load("C-1", "LOVELACE, ADA", "A", "000050000", "01");
  load("C-2", "HOPPER, GRACE BREWSTER", "A", "000100000", "02");
  load("C-3", "BABBAGE, CHARLES", "S", "000100000", "01");
  load("C-4", "TURING, ALAN", "X", "000100000", "01");
  load("C-5", "KNUTH, DONALD", "P", "000100000", "01");
  return crm;
}

test("the anti-corruption layer translates names, standings, limits and segments", () => {
  const directory = new CrmCustomerDirectory(newCrm());
  assert.deepEqual(directory.find("C-2"), {
    id: "C-2",
    displayName: "Grace Brewster Hopper",
    standing: "good",
    creditLimitCents: 100_000,
    business: true,
  });
  assert.equal(directory.find("C-1")?.business, false);
  assert.equal(directory.find("C-3")?.standing, "suspended");
  assert.equal(directory.find("C-4")?.standing, "closed");
  assert.equal(directory.find("C-9"), undefined);
});

test("an unknown CRM status is an error", () => {
  assert.throws(() => new CrmCustomerDirectory(newCrm()).find("C-5"), Error);
});

test("a retail booking is charged in full", () => {
  const { booking, billing } = createRentals(newCrm());
  assert.equal(booking.book("B-1", "C-1", "VW Golf", 3, 5000).priceCents, 15_000);
  assert.deepEqual(billing.charges(), [{ chargeId: "CH-1", customerId: "C-1", reference: "B-1", amountCents: 15_000 }]);
});

test("business customers pay ninety percent, rounded down", () => {
  assert.equal(createRentals(newCrm()).booking.book("B-2", "C-2", "Van", 3, 3333).priceCents, 8999);
});

test("the credit limit is checked after the discount", () => {
  const { booking, billing } = createRentals(newCrm());
  const refusal = { name: "BookingRefusedError", message: "over credit limit" };
  booking.book("B-3", "C-1", "Car", 10, 5000);
  assert.throws(() => booking.book("B-4", "C-1", "Car", 10, 5001), refusal);
  booking.book("B-5", "C-2", "Van", 10, 11_111);
  assert.throws(() => booking.book("B-6", "C-2", "Van", 10, 11_112), refusal);
  assert.equal(billing.charges().length, 2);
});

test("suspended and closed customers are refused", () => {
  const { booking, billing } = createRentals(newCrm());
  const name = "BookingRefusedError";
  assert.throws(() => booking.book("B-7", "C-3", "Car", 1, 100), { name, message: "customer is suspended" });
  assert.throws(() => booking.book("B-8", "C-4", "Car", 1, 100), { name, message: "customer is closed" });
  assert.deepEqual(billing.charges(), []);
});

test("bad input is rejected", () => {
  const { booking, billing } = createRentals(newCrm());
  assert.throws(() => booking.book("B-9", "C-9", "Car", 1, 100), { name: "RangeError", message: "unknown customer C-9" });
  assert.throws(() => booking.book("B-9", "C-1", "Car", 0, 100), RangeError);
  assert.deepEqual(billing.charges(), []);
});

test("booking works with any directory and billing", () => {
  const requests: ChargeRequest[] = [];
  const service = new BookingService(
    { find: (id) => ({ id, displayName: "Someone", standing: "good", creditLimitCents: 1000, business: false }) },
    {
      charge(request) {
        requests.push(request);
        return { chargeId: "X-1", ...request };
      },
      charges: () => [],
    },
  );
  assert.equal(service.book("B-1", "Z-1", "Bike", 2, 300).chargeId, "X-1");
  assert.deepEqual(requests, [{ customerId: "Z-1", reference: "B-1", amountCents: 600 }]);
});

test("billing numbers its charges", () => {
  const billing = new BillingService();
  const first = billing.charge({ customerId: "a", reference: "r1", amountCents: 10 });
  const second = billing.charge({ customerId: "b", reference: "r2", amountCents: 20 });
  assert.deepEqual(first, { chargeId: "CH-1", customerId: "a", reference: "r1", amountCents: 10 });
  assert.equal(second.chargeId, "CH-2");
  assert.deepEqual(billing.charges(), [first, second]);
});
