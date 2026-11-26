// Characterisation tests for the finders: they pass before and after the refactoring. Keep them
// green while you move the code. (customerQueries changes its API; see README.md.)
import assert from "node:assert/strict";
import { test } from "node:test";
import type { Customer } from "../customer.ts";
import { CustomerRepository } from "../customerRepository.ts";

const ANA: Customer = { name: "ana", country: "PT", active: true, orders: 12 };
const BO: Customer = { name: "bo", country: "PT", active: true, orders: 0 };
const CY: Customer = { name: "cy", country: "ES", active: true, orders: 3 };
const DEE: Customer = { name: "dee", country: "PT", active: false, orders: 40 };

const repository = new CustomerRepository([ANA, BO, CY, DEE]);

test("finders keep insertion order", () => {
  assert.deepEqual(repository.findActive(), [ANA, BO, CY]);
  assert.deepEqual(repository.findActiveInCountry("PT"), [ANA, BO]);
  assert.deepEqual(repository.findLoyalInCountry("PT", 10), [ANA]);
});

test("dormant customers are inactive or never ordered", () => {
  assert.deepEqual(repository.findDormant(), [BO, DEE]);
  assert.equal(repository.countActiveOutside("PT"), 1);
});
