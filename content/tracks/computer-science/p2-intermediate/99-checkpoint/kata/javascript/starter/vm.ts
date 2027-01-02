import type { Instr } from "./bytecode.ts";

/** Runs stack-machine bytecode and returns what it printed. */
export function run(code: readonly Instr[], maxSteps = 100_000_000): bigint[] {
  throw new Error("todo write run()");
}
