import assert from "node:assert/strict";
import { test } from "node:test";
import { MachineError, decode, disassemble, run, type Instruction } from "../machine.ts";
import { assemble } from "./assembler.ts";
import { seeded } from "./random.ts";

const WORDS: [word: number, fields: Partial<Instruction>, text: string][] = [
  [0x0000, { op: "halt" }, "halt"],
  [0x1298, { op: "add", rd: 1, rs: 2, rt: 3 }, "add r1, r2, r3"],
  [0x2e38, { op: "sub", rd: 7, rs: 0, rt: 7 }, "sub r7, r0, r7"],
  [0x5650, { op: "slt", rd: 3, rs: 1, rt: 2 }, "slt r3, r1, r2"],
  [0x623d, { op: "addi", rd: 1, rs: 0, imm: -3 }, "addi r1, r0, -3"],
  [0x621f, { op: "addi", rd: 1, rs: 0, imm: 31 }, "addi r1, r0, 31"],
  [0x7738, { op: "li", rd: 3, imm: -200 }, "li r3, -200"],
  [0x76ff, { op: "li", rd: 3, imm: 255 }, "li r3, 255"],
  [0x8444, { op: "load", rd: 2, rs: 1, imm: 4 }, "load r2, [r1+4]"],
  [0x9460, { op: "store", rd: 2, rs: 1, imm: -32 }, "store r2, [r1-32]"],
  [0x9040, { op: "store", rd: 0, rs: 1, imm: 0 }, "store r0, [r1+0]"],
  [0xa2bd, { op: "beq", rd: 1, rs: 2, imm: -3 }, "beq r1, r2, -3"],
  [0xb005, { op: "bne", rd: 0, rs: 0, imm: 5 }, "bne r0, r0, 5"],
  [0xcffb, { op: "jmp", imm: -5 }, "jmp -5"],
  [0xc7ff, { op: "jmp", imm: 2047 }, "jmp 2047"],
  // bits that the format ignores
  [0x0fff, { op: "halt" }, "halt"],
  [0x1297, { op: "add", rd: 1, rs: 2, rt: 2 }, "add r1, r2, r2"],
  [0x7fff, { op: "li", rd: 7, imm: -1 }, "li r7, -1"],
];

for (const [word, fields, text] of WORDS) {
  test(`0x${word.toString(16).padStart(4, "0")} is ${text}`, () => {
    assert.deepEqual(decode(word), { rd: 0, rs: 0, rt: 0, imm: 0, ...fields });
    assert.equal(disassemble(word), text);
  });
}

test("decode rejects bad words", () => {
  for (const word of [0xd000, 0xe123, 0xffff, -1, 0x10000, 0x11298, 2 ** 32 + 0x1298, 1.5, NaN]) {
    assert.throws(() => decode(word), RangeError, String(word));
  }
});

test("decode matches the assembler on random instructions", () => {
  const random = seeded(16);
  for (let round = 0; round < 500; round++) {
    const [rd, rs, rt, k] = [random(8), random(8), random(8), random(64) - 32];
    const line = [
      `add r${rd}, r${rs}, r${rt}`,
      `or r${rd}, r${rs}, r${rt}`,
      `addi r${rd}, r${rs}, ${k}`,
      `load r${rd}, [r${rs}${k < 0 ? "" : "+"}${k}]`,
      `bne r${rd}, r${rs}, ${k}`,
    ][round % 5]!;
    assert.equal(disassemble(assemble(line)[0]!), line);
  }
});

const SUM = `
        li r1, 100        # pointer to the array
        li r2, 10         # count
        li r3, 0          # sum
loop:
        beq r2, r0, done
        load r4, [r1+0]
        add r3, r3, r4
        addi r1, r1, 1
        addi r2, r2, -1
        jmp loop
done:
        store r3, [r0+31]
        halt
`;

const array = (base: number, values: number[]) => new Map(values.map((value, i) => [base + i, value]));

test("sum of an array", () => {
  const result = run(assemble(SUM), array(100, [5, -3, 12, 7, 0, 1, 1, 2, 3, 100]));
  assert.deepEqual(result.registers, [0, 110, 0, 128, 100, 0, 0, 0]);
  assert.equal(result.memory.get(31), 128);
});

test("the sum counts instructions, cycles and cache use", () => {
  const result = run(assemble(SUM), array(100, new Array(10).fill(1)));
  assert.equal(result.instructions, 66);
  // 10 loads over lines 25, 26, 27: 3 misses and 7 hits; the store to word 31 misses
  assert.deepEqual([result.cacheMisses, result.cacheHits], [4, 7]);
  // 66 base cycles + 11 taken branches × 2 + 4 misses × 10 + 7 hits × 1
  assert.equal(result.cycles, 66 + 22 + 40 + 7);
});

test("the trace lists the executed pcs", () => {
  const result = run(assemble("li r1, 1\nbne r1, r0, end\nli r2, 9\nend:\nhalt"));
  assert.deepEqual(result.trace, [0, 1, 3]);
  assert.equal(result.registers[2], 0);
});

test("r0 is always zero", () => {
  const program = "li r0, 5\naddi r1, r0, 1\nadd r0, r1, r1\nload r0, [r0+9]\nadd r2, r0, r0\nhalt";
  assert.deepEqual(run(assemble(program), new Map([[9, 7]])).registers.slice(0, 3), [0, 1, 0]);
});

test("arithmetic wraps at 16 bits", () => {
  const program = "li r1, 1\n" + "add r1, r1, r1\n".repeat(15) + "add r2, r1, r1\naddi r3, r1, -1\nhalt";
  assert.deepEqual(run(assemble(program)).registers.slice(1, 4), [-32768, 0, 32767]);
});

test("signed comparisons and logic", () => {
  const program = `
    li r1, -1
    li r2, 1
    slt r3, r1, r2
    slt r4, r2, r1
    and r5, r1, r2
    or r6, r0, r1
    sub r7, r2, r1
    halt
  `;
  assert.deepEqual(run(assemble(program)).registers.slice(3), [1, 0, 1, -1, 2]);
});

test("memory values wrap and only non-zero words are returned, in order", () => {
  const program = assemble("li r1, -7\nstore r1, [r0+3]\nload r2, [r0+5]\nstore r0, [r0+4]\nhalt");
  const result = run(program, new Map([[5, 0x8000], [4, 70000]]));
  assert.equal(result.registers[2], -32768);
  assert.deepEqual([...result.memory], [[3, -7], [5, -32768]]);
});

test("addresses wrap around the 16-bit space", () => {
  assert.deepEqual([...run(assemble("li r1, -1\nstore r1, [r1+2]\nhalt")).memory], [[1, -1]]);
  assert.deepEqual([...run(assemble("li r1, 5\nstore r1, [r0-1]\nhalt")).memory], [[0xffff, 5]]);
});

test("taken branches cost two extra cycles", () => {
  assert.equal(run(assemble("li r1, 1\nbeq r1, r0, 0\nhalt")).cycles, 3);
  assert.equal(run(assemble("li r1, 1\nbne r1, r0, 0\nhalt")).cycles, 5);
  assert.equal(run(assemble("jmp 0\nhalt")).cycles, 4);
});

test("conflicting addresses miss in a small cache", () => {
  const program = assemble(`
        li r1, 10
loop:
        load r2, [r0+0]
        load r3, [r0+16]
        addi r1, r1, -1
        bne r1, r0, loop
        halt
  `);
  const small = run(program);
  assert.deepEqual([small.cacheHits, small.cacheMisses], [0, 20]);
  const big = run(program, undefined, { cacheLines: 8 });
  assert.deepEqual([big.cacheHits, big.cacheMisses], [18, 2]);
  assert.equal(small.cycles - big.cycles, 18 * 9);
});

test("the shape of the cache is validated", () => {
  for (const [cacheLines, lineWords] of [[3, 4], [4, 0], [0, 4], [4, 6], [-4, 4], [0.5, 4]]) {
    assert.throws(() => run([0], new Map(), { cacheLines, lineWords }), RangeError, `${cacheLines} × ${lineWords}`);
  }
});

test("running off the program is an error", () => {
  assert.throws(() => run(assemble("li r1, 1")), MachineError);
  assert.throws(() => run(assemble("jmp -3\nhalt")), MachineError);
});

test("a program that does not halt in time is stopped", () => {
  assert.throws(() => run(assemble("loop:\njmp loop\nhalt")), MachineError);
  const threeSteps = assemble("li r1, 1\nli r2, 2\nhalt");
  assert.throws(() => run(threeSteps, new Map(), { maxSteps: 2 }), MachineError);
  assert.equal(run(threeSteps, new Map(), { maxSteps: 3 }).instructions, 3);
});

test("an invalid word anywhere is rejected before running", () => {
  assert.throws(() => run([0x0000, 0xe000]), RangeError);
});

test("factorial by repeated addition", () => {
  const result = run(assemble(`
        li r1, 7            # n
        li r2, 1            # result
outer:
        beq r1, r0, done
        li r3, 0            # product = result * n by repeated addition
        or r4, r1, r0       # counter = n
inner:
        add r3, r3, r2
        addi r4, r4, -1
        bne r4, r0, inner
        or r2, r3, r0
        addi r1, r1, -1
        jmp outer
done:
        store r2, [r0+0]
        halt
  `));
  assert.deepEqual([...result.memory], [[0, 5040]]);
  assert.equal(result.cacheMisses, 1);
});

test("bubble sort in memory", () => {
  const program = assemble(`
        li r7, 8           # n
pass:
        li r6, 0           # swapped = false
        li r1, 64          # i = base
        addi r5, r7, -1    # comparisons left
step:
        beq r5, r0, check
        load r2, [r1+0]
        load r3, [r1+1]
        slt r4, r3, r2
        beq r4, r0, next
        store r3, [r1+0]
        store r2, [r1+1]
        li r6, 1
next:
        addi r1, r1, 1
        addi r5, r5, -1
        jmp step
check:
        bne r6, r0, pass
        halt
  `);
  const { memory } = run(program, array(64, [9, -4, 300, 0, 7, -255, 12, 1]));
  const sorted = Array.from({ length: 8 }, (_, i) => memory.get(64 + i) ?? 0);
  assert.deepEqual(sorted, [-255, -4, 0, 1, 7, 9, 12, 300]);
});
