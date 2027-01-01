package dojo;

import java.util.Map;

/** A toy 16-bit load-store machine with a direct-mapped data cache and a cycle count. */
public final class Machine {
    private Machine() {}

    /** Splits a 16-bit instruction word into its fields. */
    public static Instruction decode(int word) {
        throw new UnsupportedOperationException("todo: write decode()");
    }

    /** The assembly text of one instruction word. */
    public static String disassemble(int word) {
        throw new UnsupportedOperationException("todo: write disassemble()");
    }

    public static Result run(int[] program) {
        return run(program, Map.of(), Config.DEFAULT);
    }

    public static Result run(int[] program, Map<Integer, Integer> memory) {
        return run(program, memory, Config.DEFAULT);
    }

    /** Runs a program until halt; returns registers, memory, cycles and cache statistics. */
    public static Result run(int[] program, Map<Integer, Integer> memory, Config config) {
        throw new UnsupportedOperationException("todo: write run()");
    }
}
