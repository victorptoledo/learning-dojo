const OPCODES = ["halt", "add", "sub", "and", "or", "slt", "addi", "li", "load", "store", "beq", "bne", "jmp"];

/** A small assembler for the tests: one instruction per line, `label:` lines, `#` comments. */
export function assemble(source: string): number[] {
  const labels = new Map<string, number>();
  const code: string[][] = [];
  for (const raw of source.split("\n")) {
    const line = raw.replace(/#.*/, "").trim();
    if (line.endsWith(":")) labels.set(line.slice(0, -1), code.length);
    else if (line) code.push(line.match(/[a-z]+[0-9]*|[+-]?[0-9]+/g)!);
  }

  const register = (text: string) => Number(text.slice(1));
  const immediate = (text: string, pc: number, bits: number) => {
    const value = labels.has(text) ? labels.get(text)! - (pc + 1) : Number(text);
    const limit = 2 ** (bits - 1);
    if (!(value >= -limit && value < limit)) throw new Error(`${text} does not fit in ${bits} bits`);
    return value & (2 ** bits - 1);
  };

  return code.map(([op, x = "", y = "", z = ""], pc) => {
    const opcode = OPCODES.indexOf(op!) << 12;
    switch (op) {
      case "halt":
        return opcode;
      case "jmp":
        return opcode | immediate(x, pc, 12);
      case "li":
        return opcode | (register(x) << 9) | immediate(y, pc, 9);
      case "add":
      case "sub":
      case "and":
      case "or":
      case "slt":
        return opcode | (register(x) << 9) | (register(y) << 6) | (register(z) << 3);
      default:
        return opcode | (register(x) << 9) | (register(y) << 6) | immediate(z, pc, 6);
    }
  });
}
