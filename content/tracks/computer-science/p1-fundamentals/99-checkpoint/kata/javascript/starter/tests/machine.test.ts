import assert from "node:assert/strict";
import { test } from "node:test";
import { decode, disassemble, run } from "../machine.ts";

test("decode an addi with a negative immediate", () => {
  // 0110 001 000 111101: addi r1, r0, -3
  assert.deepEqual(decode(0x623d), { op: "addi", rd: 1, rs: 0, rt: 0, imm: -3 });
  assert.equal(disassemble(0x623d), "addi r1, r0, -3");
});

test("run a tiny program", () => {
  // li r1, 5 / addi r2, r1, -3 / halt
  const result = run([0x7205, 0x647d, 0x0000]);
  assert.deepEqual(result.registers.slice(1, 3), [5, 2]);
  assert.equal(result.instructions, 3);
  assert.equal(result.cycles, 3);
});
