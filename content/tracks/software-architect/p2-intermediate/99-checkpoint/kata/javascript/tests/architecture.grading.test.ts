import assert from "node:assert/strict";
import { test } from "node:test";
import { scan } from "./gradingGraph.ts";

function uses(from: RegExp, forbidden: RegExp): string[] {
  const graph = scan("rentals");
  assert.ok(graph.has("rentals/booking/domain/bookingService.ts"), "the scan found no rental files");
  return [...graph]
    .filter(([file]) => from.test(file))
    .flatMap(([file, imports]) => [...imports].filter((used) => forbidden.test(used)).map((used) => `${file} -> ${used}`));
}

test("structure: only the anti-corruption layer and the root use the legacy CRM", () => {
  assert.deepEqual(uses(/^rentals\/(?!booking\/acl\/|app\.ts)/, /^legacy\//), []);
});

test("structure: the booking domain knows neither the acl nor billing's insides", () => {
  assert.deepEqual(uses(/^rentals\/booking\/domain\//, /^rentals\/(booking\/acl\/|billing\/(?!api\/))/), []);
});

test("structure: billing knows nothing of booking", () => {
  assert.deepEqual(uses(/^rentals\/billing\//, /^rentals\/booking\//), []);
});
