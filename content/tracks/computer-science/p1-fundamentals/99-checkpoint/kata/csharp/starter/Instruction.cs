namespace Dojo;

/// <summary>The operations, in the order of their opcodes.</summary>
public enum Op { Halt, Add, Sub, And, Or, Slt, Addi, Li, Load, Store, Beq, Bne, Jmp }

/// <summary>A decoded instruction; the fields that an operation does not use are 0.</summary>
public readonly record struct Instruction(Op Op, int Rd = 0, int Rs = 0, int Rt = 0, int Imm = 0);
