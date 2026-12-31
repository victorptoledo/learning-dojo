import assert from "node:assert/strict";
import { test } from "node:test";
import { scan } from "../fitness/importGraph.ts";

/** The imports in the rentals from one folder to another. */
function uses(from: string, to: string): string[] {
  return [...scan("rentals")]
    .filter(([file]) => file.startsWith(from))
    .flatMap(([file, imports]) => [...imports].filter((used) => used.startsWith(to)).map((used) => `${file} -> ${used}`));
}

test("structure: only the anti-corruption layer speaks to the CRM", () => {
  assert.deepEqual(uses("rentals/booking/domain/", "legacy/"), []);
});

test("structure: booking uses only billing's api", () => {
  assert.deepEqual(uses("rentals/booking/", "rentals/billing/internal/"), []);
});
