/** The instructions of the stack machine, and the errors of the compiler and the machine. */

/** Pop b, pop a, push a op b; the comparisons push 1 if they hold, else 0. */
export type BinaryOp = "ADD" | "SUB" | "MUL" | "DIV" | "MOD" | "LT" | "LE" | "GT" | "GE" | "EQ" | "NE";

export type Instr =
  | { op: "PUSH"; value: bigint } // push the value
  | { op: "LOAD"; slot: number } // push the value of a variable
  | { op: "STORE"; slot: number } // pop a value into a variable
  | { op: BinaryOp }
  | { op: "NEG" } // pop a, push -a
  | { op: "PRINT" } // pop a value and append it to the output
  | { op: "JUMP"; target: number } // continue at an instruction
  | { op: "JUMP_IF_ZERO"; target: number }; // pop a value; if it is 0, continue at an instruction

/** A lexical, syntax or name error, with the 1-based line where it was found. */
export class CompileError extends Error {
  override name = "CompileError";
  readonly line: number;

  constructor(message: string, line: number) {
    super(`line ${line}: ${message}`);
    this.line = line;
  }
}

/** The program failed while running: a division by zero, a broken stack, too many steps. */
export class VmError extends Error {
  override name = "VmError";
}
