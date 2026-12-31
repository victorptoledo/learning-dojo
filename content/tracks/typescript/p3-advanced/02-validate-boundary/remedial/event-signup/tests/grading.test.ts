import assert from "node:assert/strict";
import { test } from "node:test";
import { parseCode, parseSignup } from "../signup.ts";

const good = { name: "Ada", email: "ada@dojo.dev" };
const parse = (value: unknown) => parseSignup(JSON.stringify(value));

/** The paths of the problems, without zod's own words. */
function paths(value: unknown): string[] {
  const result = parse(value);
  assert.ok(!result.ok, "expected problems");
  return result.problems.map((problem) => problem.split(":")[0] ?? "").sort();
}

test("seats default to one, the name is trimmed and unknown fields go", () => {
  assert.deepEqual(parse({ ...good, name: "  Ada ", admin: true }), {
    ok: true,
    signup: { name: "Ada", email: "ada@dojo.dev", seats: 1 },
  });
});

test("every problem is reported with its path", () => {
  assert.deepEqual(paths({ name: "  ", email: "ada", seats: 9, diet: "keto" }), [
    "diet",
    "email",
    "name",
    "seats",
  ]);
});

test("a problem has a message after the path", () => {
  const result = parse({ ...good, seats: 9 });
  assert.ok(!result.ok);
  assert.match(result.problems[0] ?? "", /^seats: \S/);
});

test("seats are whole numbers from 1 to 4", () => {
  for (const seats of [0, 5, 1.5, "2", null]) {
    assert.deepEqual(paths({ ...good, seats }), ["seats"], String(seats));
  }
  for (const seats of [1, 4]) {
    assert.equal(parse({ ...good, seats }).ok, true);
  }
});

test("missing fields are problems", () => {
  assert.deepEqual(paths({}), ["email", "name"]);
});

test("a body that is not an object", () => {
  assert.deepEqual(paths([]), ["body"]);
  assert.deepEqual(paths(null), ["body"]);
});

test("a body that is not JSON", () => {
  for (const body of ["", "{", "name=Ada"]) {
    assert.deepEqual(parseSignup(body), { ok: false, problems: ["body: not JSON"] });
  }
});

test("ticket codes", () => {
  assert.equal(parseCode("T-123456"), "T-123456");
  for (const text of ["", "T-12345", "T-1234567", "t-123456", "xT-123456", "T-12345a"]) {
    assert.equal(parseCode(text), null, text);
  }
});
