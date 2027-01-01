import assert from "node:assert/strict";
import { test } from "node:test";
import { CrmClient } from "../legacy/crm.ts";
import { createRentals } from "../rentals/app.ts";
import { CrmCustomerDirectory } from "../rentals/booking/acl/crmCustomerDirectory.ts";

function ada(): CrmClient {
  const crm = new CrmClient();
  crm.load("C-1", { CUST_NM: "LOVELACE, ADA", STAT_CD: "A", CRDT_LMT: "000050000", SEG: "01" });
  return crm;
}

test("the CRM record is translated", () => {
  assert.deepEqual(new CrmCustomerDirectory(ada()).find("C-1"), {
    id: "C-1",
    displayName: "Ada Lovelace",
    standing: "good",
    creditLimitCents: 50_000,
    business: false,
  });
});

test("a booking is charged", () => {
  const rentals = createRentals(ada());
  assert.deepEqual(rentals.booking.book("B-1", "C-1", "VW Golf", 3, 5000), {
    bookingId: "B-1",
    customerId: "C-1",
    vehicle: "VW Golf",
    days: 3,
    priceCents: 15_000,
    chargeId: "CH-1",
  });
  assert.equal(rentals.billing.charges().length, 1);
});
