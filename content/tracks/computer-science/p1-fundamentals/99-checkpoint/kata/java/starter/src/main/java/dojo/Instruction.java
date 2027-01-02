package dojo;

/** A decoded instruction; the fields that an operation does not use are 0. */
public record Instruction(Op op, int rd, int rs, int rt, int imm) {}
