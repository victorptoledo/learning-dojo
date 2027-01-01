import assert from "node:assert/strict";
import { test } from "node:test";
import { evaluate, parse, toSexpr, tokenize } from "../expr.ts";

test("the tokens of a small expression", () => {
  assert.deepEqual(tokenize("x*2"), [
    { kind: "ident", text: "x", pos: 0 },
    { kind: "op", text: "*", pos: 1 },
    { kind: "number", text: "2", pos: 2 },
    { kind: "eof", text: "", pos: 3 },
  ]);
});

test("precedence shows in the tree", () => {
  assert.equal(toSexpr(parse("1 + 2 * x")), "(+ 1 (* 2 x))");
});

test("evaluate reads a variable", () => {
  assert.equal(evaluate(parse("1 + 2 * x"), { x: 10 }), 21);
});
