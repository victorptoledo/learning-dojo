import assert from "node:assert/strict";
import { test } from "node:test";
import type { Customer } from "../customer.ts";
import { where } from "../customerQueries.ts";
import { CustomerRepository } from "../customerRepository.ts";
import { active, and, inCountry, isSatisfiedBy, minOrders, not, or } from "../customerSpec.ts";
import { classBody, code, rawSource } from "./support.ts";

const customer = (name: string, country: string, isActive: boolean, orders: number): Customer => ({ name, country, active: isActive, orders });
const ANA = customer("ana", "PT", true, 12);
const BO = customer("bo", "PT", true, 0);
const CY = customer("cy", "ES", true, 3);
const DEE = customer("dee", "PT", false, 40);
const EVA = customer("eva", "FR", false, 0);
const repository = new CustomerRepository([ANA, BO, CY, DEE, EVA]);

test("the old finders answer as before", () => {
  assert.deepEqual(repository.findActive(), [ANA, BO, CY]);
  assert.deepEqual(repository.findActiveInCountry("ES"), [CY]);
  assert.deepEqual(repository.findLoyalInCountry("PT", 1), [ANA]);
  assert.deepEqual(repository.findDormant(), [BO, DEE, EVA]);
  assert.equal(repository.countActiveOutside("PT"), 1);
  assert.equal(repository.countActiveOutside("IT"), 3);
});

test("specs combine without new finders", () => {
  assert.deepEqual(repository.findAll(minOrders(3)), [ANA, CY, DEE]);
  assert.deepEqual(repository.findAll(not(active())), [DEE, EVA]);
  assert.deepEqual(repository.findAll(or(inCountry("ES"), minOrders(10))), [ANA, CY, DEE]);
  assert.equal(repository.count(and(inCountry("PT"), minOrders(10))), 2);
  assert.deepEqual(repository.findAll(and(active(), not(active()))), []);
});

test("combinators build plain, frozen data", () => {
  assert.deepEqual(and(active(), inCountry("PT")), { kind: "and", left: { kind: "active" }, right: { kind: "inCountry", country: "PT" } });
  assert.deepEqual(or(minOrders(2), not(active())), { kind: "or", left: { kind: "minOrders", count: 2 }, right: { kind: "not", spec: { kind: "active" } } });
  assert.ok(Object.isFrozen(and(active(), active())), "specs should be frozen");
  assert.ok(isSatisfiedBy(not(inCountry("FR")), ANA));
});

test("SQL uses placeholders and keeps parameter order", () => {
  assert.deepEqual(where(active()), { clause: "active = TRUE", params: [] });
  assert.deepEqual(where(and(active(), inCountry("PT"))), { clause: "(active = TRUE AND country = ?)", params: ["PT"] });
  assert.deepEqual(where(and(and(active(), inCountry("PT")), minOrders(10))), { clause: "((active = TRUE AND country = ?) AND orders >= ?)", params: ["PT", 10] });
  assert.deepEqual(where(or(not(active()), not(minOrders(1)))), { clause: "(NOT (active = TRUE) OR NOT (orders >= ?))", params: [1] });
  assert.deepEqual(where(not(or(inCountry("ES"), minOrders(5)))), { clause: "NOT (country = ? OR orders >= ?)", params: ["ES", 5] });
});

test("hostile values stay out of the SQL text", () => {
  const evil = "x' OR '1'='1";
  assert.deepEqual(where(inCountry(evil)), { clause: "country = ?", params: [evil] });
});

test("structure: conditions live only in the specs", () => {
  const body = classBody(code("customerRepository.ts"), "CustomerRepository");
  for (const forbidden of [/\.active\b/, /\.country\b/, /\.orders\b/, /\bfor\s*\(/, /\bif\s*\(/]) {
    assert.doesNotMatch(body, forbidden, `CustomerRepository should express every finder as a spec; found ${forbidden.source}`);
  }
  for (const file of ["customerSpec.ts", "customerQueries.ts"]) {
    assert.match(code(file), /switch\s*\(\s*\w+\.kind\s*\)/, `${file}: switch on the spec's kind`);
    assert.doesNotMatch(code(file), /\binstanceof\b/, `${file}: switch on the spec's kind instead of instanceof`);
  }
  assert.ok(!rawSource("customerQueries.ts").includes("'"), "values must never be quoted into the SQL text");
});
