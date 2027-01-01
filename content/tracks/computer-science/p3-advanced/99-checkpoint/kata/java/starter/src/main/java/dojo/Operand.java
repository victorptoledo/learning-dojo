package dojo;

/** A number, or the value of one of the thread's registers. */
public sealed interface Operand {
    record Lit(int value) implements Operand {}

    record Reg(String name) implements Operand {}

    static Operand lit(int value) {
        return new Lit(value);
    }

    static Operand reg(String name) {
        return new Reg(name);
    }
}
