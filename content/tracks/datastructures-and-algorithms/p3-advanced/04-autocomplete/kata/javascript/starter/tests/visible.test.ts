import assert from "node:assert/strict";
import { test } from "node:test";
import { Autocomplete } from "../autocomplete.ts";

test("the example of the README", () => {
  const ac = new Autocomplete();
  ac.add("card");
  ac.add("care", 3);
  ac.add("cat", 5);
  ac.add("car", 3);
  assert.equal(ac.countWithPrefix("car"), 3);
  assert.deepEqual(ac.suggest("ca", 3), ["cat", "car", "care"]);
  assert.equal(ac.remove("card"), true);
  assert.equal(ac.nodeCount, 5);
});
