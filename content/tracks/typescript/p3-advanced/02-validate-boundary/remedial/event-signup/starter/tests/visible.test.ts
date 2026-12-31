import assert from "node:assert/strict";
import { test } from "node:test";
import { parseSignup } from "../signup.ts";

test("a complete signup", () => {
  const body = '{"name":"Ada","email":"ada@dojo.dev","seats":2,"diet":"vegan"}';
  assert.deepEqual(parseSignup(body), { ok: true, signup: JSON.parse(body) });
});
