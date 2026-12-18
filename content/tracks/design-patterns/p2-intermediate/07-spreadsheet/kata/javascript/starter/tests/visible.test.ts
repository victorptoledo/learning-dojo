import assert from "node:assert/strict";
import { test } from "node:test";
import { parse } from "../formula.ts";
import { Range } from "../range.ts";
import { Sheet } from "../sheet.ts";

test("formulas follow precedence", () => {
  assert.equal(parse("1+2*3").eval(() => 0), 7);
  assert.equal(parse("(1+2)*3").eval(() => 0), 9);
});

test("ranges walk row by row", () => {
  assert.deepEqual([...Range.parse("A1:B2")], ["A1", "B1", "A2", "B2"]);
});

test("formulas follow their inputs", () => {
  const sheet = new Sheet();
  sheet.set("A1", "2");
  sheet.set("B1", "=A1*3");
  sheet.set("A1", "5");
  assert.equal(sheet.value("B1"), 15);
});
