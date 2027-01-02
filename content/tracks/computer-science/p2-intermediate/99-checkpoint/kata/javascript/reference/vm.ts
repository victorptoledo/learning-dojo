import { VmError, type BinaryOp, type Instr } from "./bytecode.ts";

/** Runs stack-machine bytecode and returns what it printed. */
export function run(code: readonly Instr[], maxSteps = 100_000_000): bigint[] {
  const stack: bigint[] = [];
  const slots: bigint[] = [];
  const output: bigint[] = [];
  const pop = (): bigint => {
    const value = stack.pop();
    if (value === undefined) throw new VmError("the stack is empty");
    return value;
  };

  let pc = 0;
  for (let steps = 0; pc !== code.length; steps++) {
    const instr = code[pc];
    if (!instr) throw new VmError(`jump outside the program: ${pc}`);
    if (steps === maxSteps) throw new VmError(`no end after ${maxSteps} instructions`);
    pc++;
    switch (instr.op) {
      case "PUSH":
        stack.push(instr.value);
        break;
      case "LOAD":
        stack.push(slots[instr.slot] ?? 0n);
        break;
      case "STORE":
        slots[instr.slot] = pop();
        break;
      case "NEG":
        stack.push(BigInt.asIntN(64, -pop()));
        break;
      case "PRINT":
        output.push(pop());
        break;
      case "JUMP":
        pc = instr.target;
        break;
      case "JUMP_IF_ZERO":
        if (pop() === 0n) pc = instr.target;
        break;
      default: {
        const b = pop();
        const a = pop();
        stack.push(BigInt.asIntN(64, apply(instr.op, a, b)));
      }
    }
  }
  return output;
}

function apply(op: BinaryOp, a: bigint, b: bigint): bigint {
  switch (op) {
    case "ADD":
      return a + b;
    case "SUB":
      return a - b;
    case "MUL":
      return a * b;
    case "DIV":
    case "MOD":
      if (b === 0n) throw new VmError("division by zero");
      return op === "DIV" ? a / b : a % b;
    case "LT":
      return a < b ? 1n : 0n;
    case "LE":
      return a <= b ? 1n : 0n;
    case "GT":
      return a > b ? 1n : 0n;
    case "GE":
      return a >= b ? 1n : 0n;
    case "EQ":
      return a === b ? 1n : 0n;
    case "NE":
      return a !== b ? 1n : 0n;
  }
}
