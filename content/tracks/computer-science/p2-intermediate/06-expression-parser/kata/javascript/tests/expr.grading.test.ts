import assert from "node:assert/strict";
import { test } from "node:test";
import { EvalError, ParseError, evaluate, parse, toSexpr, tokenize, type Node, type Operator } from "../expr.ts";
import { seeded } from "./random.ts";

const value = (source: string, env?: Record<string, number>) => evaluate(parse(source), env);
const failsAt = (run: () => unknown, pos: number, source: string) =>
  assert.throws(
    run,
    (error) => error instanceof ParseError && error.pos === pos && error.message.endsWith(`at position ${pos}`),
    `"${source}" should fail at ${pos}`,
  );

/** Tokens as "kind text@pos", in one line. */
const tokens = (source: string) => tokenize(source).map((t) => `${t.kind} ${t.text}@${t.pos}`).join("  ");

test("tokens have kinds, texts and positions", () => {
  assert.equal(
    tokens("  max(a_1, 3.25)^2 "),
    "ident max@2  op (@5  ident a_1@6  op ,@9  number 3.25@11  op )@15  op ^@16  number 2@17  eof @19",
  );
  assert.equal(tokens("10 2.5\t\n7"), "number 10@0  number 2.5@3  number 7@8  eof @9");
});

test("empty input is just the end", () => {
  assert.equal(tokens(""), "eof @0");
  assert.equal(tokens("   "), "eof @3");
});

test("unknown characters are rejected with their position", () => {
  const cases: [string, number][] = [
    ["3.", 1], ["1.2.3", 3], [".5", 0], ["1 & 2", 2], ["a = 1", 2], ["x#", 1], ["é", 0], ["aé", 1], ["٣", 0],
  ];
  for (const [source, pos] of cases) failsAt(() => tokenize(source), pos, source);
});

const TREES: [source: string, tree: string][] = [
  ["42", "42"], ["2.5", "2.5"], ["2.0", "2"], ["x", "x"], ["1 + 2 * 3", "(+ 1 (* 2 3))"],
  ["(1 + 2) * 3", "(* (+ 1 2) 3)"], ["a - b - c", "(- (- a b) c)"], ["a / b * c % d", "(% (* (/ a b) c) d)"],
  ["2 ^ 3 ^ 2", "(^ 2 (^ 3 2))"], ["a - b - c * 2 ^ 3 ^ 2", "(- (- a b) (* c (^ 2 (^ 3 2))))"],
  ["-x", "(neg x)"], ["--x", "(neg (neg x))"], ["-2 ^ 2", "(neg (^ 2 2))"], ["2 ^ -1", "(^ 2 (neg 1))"],
  ["2 * -3", "(* 2 (neg 3))"], ["1 - -1", "(- 1 (neg 1))"], ["f()", "(call f)"],
  ["max(a, b + 1, 3)", "(call max a (+ b 1) 3)"],
  ["max(1, min(2, 3)) ^ 2", "(^ (call max 1 (call min 2 3)) 2)"], ["((((x))))", "x"],
];

for (const [source, tree] of TREES) {
  test(`${source} is ${tree}`, () => {
    assert.equal(toSexpr(parse(source)), tree);
  });
}

test("parse builds the documented nodes", () => {
  assert.deepEqual(parse("-f(x) + 2.0"), {
    kind: "binary",
    op: "+",
    left: { kind: "neg", operand: { kind: "call", name: "f", args: [{ kind: "var", name: "x" }] } },
    right: { kind: "num", value: 2 },
  });
});

test("deep nesting", () => {
  assert.deepEqual(parse("(".repeat(100) + "1" + ")".repeat(100)), { kind: "num", value: 1 });
  assert.equal(value("1" + " + 1".repeat(299)), 300);
});

test("syntax errors point at the offending token", () => {
  const cases: [string, number][] = [
    ["", 0], ["1 +", 3], ["(1 + 2", 6], ["1 + 2)", 5], ["1 2", 2], ["* 3", 0], ["f(1,)", 4], ["f(1 2)", 4],
    ["x y", 2], ["()", 1], ["2 ^", 3],
  ];
  for (const [source, pos] of cases) failsAt(() => parse(source), pos, source);
});

test("evaluate does the arithmetic", () => {
  assert.equal(value("a - b - c * 2 ^ 3 ^ 2", { a: 10, b: 3, c: 1 }), -505);
  const cases: [string, number][] = [
    ["7 / 2", 3.5], ["7 % 3", 1], ["-7 % 3", -1], ["-2 ^ 2", -4], ["2 ^ -1", 0.5], ["0.1 + 0.2", 0.1 + 0.2],
  ];
  for (const [source, expected] of cases) assert.equal(value(source), expected, source);
});

test("evaluate calls functions", () => {
  assert.equal(value("max(1, x, 3)", { x: 9 }), 9);
  assert.equal(value("min(4, 2) + abs(-5)"), 7);
  assert.equal(value("sqrt(16)"), 4);
});

test("evaluation errors", () => {
  const sources = [
    "y + 1", "nope(1)", "1 / 0", "5 % (2 - 2)", "0 ^ -1", "sqrt(-1)", "min()", "abs(1, 2)", "max", "toString",
    "constructor(1)",
  ];
  for (const source of sources) assert.throws(() => value(source, { x: 1 }), EvalError, source);
});

const ENV = { x: 3, y: -7 };

/** A random tree, its text with as few parentheses as possible, and its value. */
interface Sample {
  node: Node;
  text: string;
  level: number;
  value: number;
}

const [SUM, PRODUCT, UNARY, POWER, ATOM] = [1, 2, 3, 4, 5] as const;
const inside = (sample: Sample, least: number) => (sample.level < least ? `(${sample.text})` : sample.text);

function randomSample(random: (n: number) => number, depth: number): Sample {
  const kind = depth === 0 ? random(2) : random(10);
  if (kind === 0) {
    const n = random(21);
    return { node: { kind: "num", value: n }, text: String(n), level: ATOM, value: n };
  }
  if (kind === 1) {
    const name = random(2) === 0 ? "x" : "y";
    return { node: { kind: "var", name }, text: name, level: ATOM, value: ENV[name] };
  }
  const a = randomSample(random, depth - 1);
  const binary = (op: Operator, right: Node): Node => ({ kind: "binary", op, left: a.node, right });
  if (kind === 2) {
    return { node: { kind: "neg", operand: a.node }, text: `-${inside(a, UNARY)}`, level: UNARY, value: -a.value };
  }
  if (kind === 3) {
    const n = random(4);
    return { node: binary("^", { kind: "num", value: n }), text: `${inside(a, ATOM)}^${n}`, level: POWER, value: a.value ** n };
  }
  const b = randomSample(random, depth - 1);
  if (kind === 4) {
    const node: Node = { kind: "call", name: "max", args: [a.node, b.node] };
    return { node, text: `max(${a.text}, ${b.text})`, level: ATOM, value: Math.max(a.value, b.value) };
  }
  if (kind < 7) {
    return { node: binary("+", b.node), text: `${inside(a, SUM)} + ${inside(b, PRODUCT)}`, level: SUM, value: a.value + b.value };
  }
  if (kind < 9) {
    return { node: binary("-", b.node), text: `${inside(a, SUM)} - ${inside(b, PRODUCT)}`, level: SUM, value: a.value - b.value };
  }
  return { node: binary("*", b.node), text: `${inside(a, PRODUCT)}*${inside(b, UNARY)}`, level: PRODUCT, value: a.value * b.value };
}

test("random trees survive printing and parsing", () => {
  const random = seeded(2026);
  for (let round = 0; round < 1500; round++) {
    const sample = randomSample(random, 5);
    const parsed = parse(sample.text);
    assert.deepEqual(parsed, sample.node, sample.text);
    assert.equal(evaluate(parsed, ENV), sample.value, sample.text);
  }
});
