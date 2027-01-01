/** A toy 16-bit load-store machine with a direct-mapped data cache and a cycle count. */

/** The operations, in the order of their opcodes. */
export const OPS = [
  "halt", "add", "sub", "and", "or", "slt", "addi", "li", "load", "store", "beq", "bne", "jmp",
] as const;

export type Op = (typeof OPS)[number];

/** A decoded instruction; the fields that an operation does not use are 0. */
export interface Instruction {
  op: Op;
  rd: number;
  rs: number;
  rt: number;
  imm: number;
}

/** The shape of the cache, and how many instructions a program may run. */
export interface Options {
  cacheLines?: number;
  lineWords?: number;
  maxSteps?: number;
}

export interface Result {
  registers: number[];
  memory: Map<number, number>;
  cycles: number;
  instructions: number;
  cacheHits: number;
  cacheMisses: number;
  trace: number[];
}

/** The program did something the machine cannot do. */
export class MachineError extends Error {
  override name = "MachineError";
}

/** Splits a 16-bit instruction word into its fields. */
export function decode(word: number): Instruction {
  const op = Number.isInteger(word) ? OPS[Math.floor(word / 0x1000)] : undefined;
  if (!op) throw new RangeError(`not an instruction: ${word}`);
  const rd = (word >> 9) & 7;
  const rs = (word >> 6) & 7;
  const none = { rd: 0, rs: 0, rt: 0, imm: 0 };
  switch (op) {
    case "halt":
      return { op, ...none };
    case "jmp":
      return { op, ...none, imm: signExtend(word, 12) };
    case "li":
      return { op, ...none, rd, imm: signExtend(word, 9) };
    case "add":
    case "sub":
    case "and":
    case "or":
    case "slt":
      return { op, rd, rs, rt: (word >> 3) & 7, imm: 0 };
    default:
      return { op, rd, rs, rt: 0, imm: signExtend(word, 6) };
  }
}

/** The assembly text of one instruction word. */
export function disassemble(word: number): string {
  const { op, rd, rs, rt, imm } = decode(word);
  switch (op) {
    case "halt":
      return op;
    case "jmp":
      return `${op} ${imm}`;
    case "li":
      return `${op} r${rd}, ${imm}`;
    case "load":
    case "store":
      return `${op} r${rd}, [r${rs}${imm < 0 ? "" : "+"}${imm}]`;
    case "addi":
    case "beq":
    case "bne":
      return `${op} r${rd}, r${rs}, ${imm}`;
    default:
      return `${op} r${rd}, r${rs}, r${rt}`;
  }
}

/** Runs a program until halt; returns registers, memory, cycles and cache statistics. */
export function run(
  program: readonly number[],
  memory: ReadonlyMap<number, number> = new Map(),
  { cacheLines = 4, lineWords = 4, maxSteps = 100_000 }: Options = {},
): Result {
  if (!isPowerOfTwo(cacheLines) || !isPowerOfTwo(lineWords)) {
    throw new RangeError("the cache lines and the words of a line must be powers of two");
  }
  const code = program.map(decode);
  const words = new Int16Array(1 << 16);
  for (const [address, value] of memory) words[address & 0xffff] = value;
  const registers = new Int16Array(8);
  const slots = new Array<number>(cacheLines).fill(-1);
  const trace: number[] = [];
  let [cycles, cacheHits, cacheMisses] = [0, 0, 0];

  /** Brings the line of an address into the cache. */
  function touch(address: number): void {
    const line = Math.floor(address / lineWords);
    const slot = line % cacheLines;
    if (slots[slot] === line) {
      cacheHits++;
      cycles += 1;
    } else {
      cacheMisses++;
      cycles += 10;
      slots[slot] = line;
    }
  }

  let pc = 0;
  for (;;) {
    const instruction = code[pc];
    if (!instruction) throw new MachineError(`pc ${pc} is outside the program`);
    if (trace.length === maxSteps) throw new MachineError(`no halt after ${maxSteps} instructions`);
    const { op, rd, rs, rt, imm } = instruction;
    trace.push(pc);
    cycles++;
    pc++;
    if (op === "halt") break;
    const [a, b, d] = [registers[rs]!, registers[rt]!, registers[rd]!];
    const address = (a + imm) & 0xffff;
    let taken = false;
    switch (op) {
      case "add":
        registers[rd] = a + b;
        break;
      case "beq":
        taken = d === a;
        break;
      // ... the other instructions; a taken branch adds imm to pc and 2 to cycles
      case "sub":
        registers[rd] = a - b;
        break;
      case "and":
        registers[rd] = a & b;
        break;
      case "or":
        registers[rd] = a | b;
        break;
      case "slt":
        registers[rd] = a < b ? 1 : 0;
        break;
      case "addi":
        registers[rd] = a + imm;
        break;
      case "li":
        registers[rd] = imm;
        break;
      case "load":
        touch(address);
        registers[rd] = words[address]!;
        break;
      case "store":
        touch(address);
        words[address] = d;
        break;
      case "bne":
        taken = d !== a;
        break;
      case "jmp":
        taken = true;
        break;
    }
    registers[0] = 0;
    if (taken) {
      pc += imm;
      cycles += 2;
    }
  }
  return {
    registers: [...registers],
    memory: new Map([...words.entries()].filter(([, value]) => value !== 0)),
    cycles,
    instructions: trace.length,
    cacheHits,
    cacheMisses,
    trace,
  };
}

const signExtend = (value: number, bits: number) => (value << (32 - bits)) >> (32 - bits);

const isPowerOfTwo = (n: number) => Number.isInteger(n) && n > 0 && Number.isInteger(Math.log2(n));
