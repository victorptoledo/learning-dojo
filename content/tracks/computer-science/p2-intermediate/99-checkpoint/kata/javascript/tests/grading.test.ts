import assert from "node:assert/strict";
import { test } from "node:test";
import { CompileError, VmError, type BinaryOp, type Instr } from "../bytecode.ts";
import { compile } from "../compiler.ts";
import { run } from "../vm.ts";
import { seeded } from "./random.ts";

const MAX = 2n ** 63n - 1n;
const MIN = -(2n ** 63n);

/** Bytecode from a text such as "PUSH 1, PRINT". */
function code(text: string): Instr[] {
  return text.split(",").filter((part) => part.trim()).map((part): Instr => {
    const [op = "", arg = ""] = part.trim().split(" ");
    switch (op) {
      case "PUSH":
        return { op, value: BigInt(arg) };
      case "LOAD":
      case "STORE":
        return { op, slot: Number(arg) };
      case "JUMP":
      case "JUMP_IF_ZERO":
        return { op, target: Number(arg) };
      default:
        return { op: op as BinaryOp | "NEG" | "PRINT" };
    }
  });
}

const out = (program: string) => run(compile(program));

// ---- bytecode -----------------------------------------------------------------------------

test("bytecode", () => {
  const cases: [source: string, expected: string][] = [
    ["print 7 - 2 - 1", "PUSH 7, PUSH 2, SUB, PUSH 1, SUB, PRINT"],
    ["print (1 + 2) * 3", "PUSH 1, PUSH 2, ADD, PUSH 3, MUL, PRINT"],
    ["print --4 % 3", "PUSH 4, NEG, NEG, PUSH 3, MOD, PRINT"],
    ["print 1 + 2 <= 3 * 4", "PUSH 1, PUSH 2, ADD, PUSH 3, PUSH 4, MUL, LE, PRINT"],
    [`print ${MAX}`, `PUSH ${MAX}, PRINT`],
  ];
  for (const [source, expected] of cases) assert.deepEqual(compile(source), code(expected), source);
});

test("variables get slots in the order of their declarations", () => {
  assert.deepEqual(
    compile("let x = 5; let y = 6\nx = y - x; print x"),
    code("PUSH 5, STORE 0, PUSH 6, STORE 1, LOAD 1, LOAD 0, SUB, STORE 0, LOAD 0, PRINT"),
  );
});

test("comparisons compile to one instruction each", () => {
  for (const [symbol, op] of [["<", "LT"], ["<=", "LE"], [">", "GT"], [">=", "GE"], ["==", "EQ"], ["!=", "NE"]] as const) {
    assert.deepEqual(compile(`print 1 ${symbol} 2`), code(`PUSH 1, PUSH 2, ${op}, PRINT`), symbol);
  }
});

test("while compiles to a conditional exit and a backward jump", () => {
  assert.deepEqual(
    compile("let i = 0\nwhile i < 3 {\n  print i\n  i = i + 1\n}\n"),
    code(
      "PUSH 0, STORE 0, LOAD 0, PUSH 3, LT, JUMP_IF_ZERO 13," +
        "LOAD 0, PRINT, LOAD 0, PUSH 1, ADD, STORE 0, JUMP 2",
    ),
  );
});

test("if and else compile to two jumps", () => {
  assert.deepEqual(
    compile("if 1 { print 10 } else { print 20 }"),
    code("PUSH 1, JUMP_IF_ZERO 5, PUSH 10, PRINT, JUMP 7, PUSH 20, PRINT"),
  );
  assert.deepEqual(
    compile("if 0 { print 10 }\nprint 30"),
    code("PUSH 0, JUMP_IF_ZERO 4, PUSH 10, PRINT, PUSH 30, PRINT"),
  );
});

test("empty programs and comments compile to nothing", () => {
  assert.deepEqual(compile(""), []);
  assert.deepEqual(compile("\n\n  # just a comment\n;;\n"), []);
  assert.deepEqual(compile("print 1 # one\n"), code("PUSH 1, PRINT"));
});

// ---- running ------------------------------------------------------------------------------

test("division truncates towards zero", () => {
  assert.deepEqual(out("print -7 / 2; print -7 % 2; print 7 / 2; print 7 % -2; print 7 / -2"), [-3n, -1n, 3n, 1n, -3n]);
});

test("arithmetic wraps at 64 bits", () => {
  assert.deepEqual(out(`print 2000000000 * 2; print ${MAX} + 1; print -${MAX} - 2`), [4_000_000_000n, MIN, MAX]);
  assert.deepEqual(
    out(`let min = -${MAX} - 1; print -min; print min / -1; print min % -1; print min * -1`),
    [MIN, MIN, 0n, MIN],
  );
});

test("comparisons produce one or zero", () => {
  const program = "print 1 < 2; print 2 < 1; print 2 <= 2; print 3 > 2; print 3 >= 4; print 5 == 5; print 5 != 6";
  assert.deepEqual(out(program), [1n, 0n, 1n, 1n, 0n, 1n, 1n]);
});

test("else-if chains", () => {
  const program = `
    let n = 0
    while n < 4 {
      if n == 0 { print 100 } else if n == 1 { print 200 } else { print n }
      n = n + 1
    }
  `;
  assert.deepEqual(out(program), [100n, 200n, 2n, 3n]);
});

test("fibonacci", () => {
  // `let t` inside the loop body is compiled once, so it is fine to run it many times
  const program = `
    let a = 0
    let b = 1
    let n = 0
    while n < 10 {
      print a
      let t = 0
      t = a + b; a = b; b = t
      n = n + 1
    }
  `;
  assert.deepEqual(out(program), [0n, 1n, 1n, 2n, 3n, 5n, 8n, 13n, 21n, 34n]);
});

test("Euclid's algorithm and nested loops", () => {
  const gcd = `
    let a = 1071
    let b = 462
    while b != 0 { let t = b; b = a % b; a = t }
    print a
  `;
  assert.deepEqual(out(gcd), [21n]);
  const primes = `
    let n = 2
    while n < 30 {
      let d = 2
      let prime = 1
      while d * d <= n {
        if n % d == 0 { prime = 0 }
        d = d + 1
      }
      if prime { print n }
      n = n + 1
    }
  `;
  assert.deepEqual(out(primes), [2n, 3n, 5n, 7n, 11n, 13n, 17n, 19n, 23n, 29n]);
});

// ---- errors -------------------------------------------------------------------------------

const COMPILE_ERRORS: [source: string, line: number][] = [
  ["print x", 1],
  ["let a = 1\nprint a + b", 2],
  ["let a = 1\n\nlet a = 2", 3],
  ["let x = x + 1", 1],
  ["y = 3", 1],
  ["print (1 + 2", 1],
  ["print 1 +\nprint 2", 1],
  ["while 1 { print 1", 1],
  ["if 1 { print 1 }\nelse { print 2 }", 2],
  ["print 1 2", 1],
  ["let = 4", 1],
  ["print 1 < 2 < 3", 1],
  ["\n\nprint 1 & 2", 3],
  ["print 9223372036854775808", 1],
  ["let print = 1", 1],
  ["}", 1],
];

for (const [source, line] of COMPILE_ERRORS) {
  test(`${JSON.stringify(source)} is an error at line ${line}`, () => {
    assert.throws(
      () => compile(source),
      (error) => {
        assert.ok(error instanceof CompileError, String(error));
        assert.equal(error.line, line);
        assert.ok(error.message.startsWith(`line ${line}: `), error.message);
        return true;
      },
    );
  });
}

test("division by zero is a VM error", () => {
  assert.throws(() => out("let z = 0\nprint 1 / z"), VmError);
  assert.throws(() => out("print 5 % (2 - 2)"), VmError);
});

test("endless loops hit the step limit", () => {
  const endless = compile("while 1 { }");
  assert.throws(() => run(endless, 1_000), VmError);
  assert.deepEqual(run(code("PUSH 1, PRINT"), 2), [1n]);
  assert.throws(() => run(code("PUSH 1, PRINT"), 1), VmError);
});

test("the machine rejects broken bytecode", () => {
  for (const broken of ["ADD", "PUSH 1, ADD", "PRINT", "STORE 0", "NEG", "JUMP 5", "PUSH 0, JUMP_IF_ZERO -1"]) {
    assert.throws(() => run(code(broken)), VmError, broken);
  }
});

test("handwritten bytecode runs", () => {
  assert.deepEqual(run(code("JUMP 1")), []);
  const countdown = code(
    "PUSH 3, STORE 0, LOAD 0, JUMP_IF_ZERO 11, LOAD 0, PRINT," +
      "LOAD 0, PUSH 1, SUB, STORE 0, JUMP 2",
  );
  assert.deepEqual(run(countdown), [3n, 2n, 1n]);
});

/** The text of a random expression and its value. */
function randomExpression(random: (n: number) => number, depth: number): [text: string, value: bigint] {
  if (depth === 0 || random(4) === 0) {
    const n = random(50);
    return [String(n), BigInt(n)];
  }
  const kind = random(5);
  const [left, a] = randomExpression(random, depth - 1);
  if (kind === 0) return [`-(${left})`, BigInt.asIntN(64, -a)];
  const [right, b] = randomExpression(random, depth - 1);
  switch (kind) {
    case 1:
      return [`(${left} + ${right})`, BigInt.asIntN(64, a + b)];
    case 2:
      return [`(${left} - ${right})`, BigInt.asIntN(64, a - b)];
    case 3:
      return [`(${left} * ${right})`, BigInt.asIntN(64, a * b)];
    default:
      return [`(${left} < ${right})`, a < b ? 1n : 0n];
  }
}

test("random expressions", () => {
  const random = seeded(64);
  for (let round = 0; round < 500; round++) {
    const [text, value] = randomExpression(random, 4);
    assert.deepEqual(out(`print ${text}`), [value], text);
  }
});

test("a long loop runs quickly", () => {
  const program = `
    let i = 0
    let sum = 0
    while i < 300000 { sum = sum + i % 7; i = i + 1 }
    print sum
  `;
  let expected = 0;
  for (let k = 0; k < 300_000; k++) expected += k % 7;
  const started = performance.now();
  assert.deepEqual(out(program), [BigInt(expected)]);
  assert.ok(performance.now() - started < 10_000, "too slow");
});
