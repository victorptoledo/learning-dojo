package dojo;

/** One atomic step of a thread. */
public sealed interface Instr {
    record Load(String register, String variable) implements Instr {}

    record Store(String variable, Operand operand) implements Instr {}

    record Assign(String register, Operand operand) implements Instr {}

    record Add(String register, Operand operand) implements Instr {}

    record Cas(String register, String variable, Operand expected, Operand replacement) implements Instr {}

    record Lock(String name) implements Instr {}

    record Unlock(String name) implements Instr {}

    record Jump(int target) implements Instr {}

    record JumpIf(String register, Comparison comparison, Operand operand, int target) implements Instr {}

    record Critical() implements Instr {}
}
