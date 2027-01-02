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
  throw new Error("todo write decode()");
}

/** The assembly text of one instruction word. */
export function disassemble(word: number): string {
  throw new Error("todo write disassemble()");
}

/** Runs a program until halt; returns registers, memory, cycles and cache statistics. */
export function run(
  program: readonly number[],
  memory: ReadonlyMap<number, number> = new Map(),
  { cacheLines = 4, lineWords = 4, maxSteps = 100_000 }: Options = {},
): Result {
  throw new Error("todo write run()");
}
