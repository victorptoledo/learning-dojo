package dojo;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.SortedMap;
import java.util.TreeMap;
import java.util.stream.IntStream;

/** A toy 16-bit load-store machine with a direct-mapped data cache and a cycle count. */
public final class Machine {
    private Machine() {}

    /** Splits a 16-bit instruction word into its fields. */
    public static Instruction decode(int word) {
        int opcode = word >> 12;
        if (opcode < 0 || opcode >= Op.values().length) {
            throw new IllegalArgumentException("not an instruction: " + word);
        }
        Op op = Op.values()[opcode];
        int rd = word >> 9 & 7;
        int rs = word >> 6 & 7;
        return switch (op) {
            case HALT -> new Instruction(op, 0, 0, 0, 0);
            case JMP -> new Instruction(op, 0, 0, 0, signExtend(word, 12));
            case LI -> new Instruction(op, rd, 0, 0, signExtend(word, 9));
            case ADD, SUB, AND, OR, SLT -> new Instruction(op, rd, rs, word >> 3 & 7, 0);
            case ADDI, LOAD, STORE, BEQ, BNE -> new Instruction(op, rd, rs, 0, signExtend(word, 6));
        };
    }

    /** The assembly text of one instruction word. */
    public static String disassemble(int word) {
        Instruction i = decode(word);
        String name = i.op().name().toLowerCase(Locale.ROOT);
        return switch (i.op()) {
            case HALT -> name;
            case JMP -> "%s %d".formatted(name, i.imm());
            case LI -> "%s r%d, %d".formatted(name, i.rd(), i.imm());
            case ADD, SUB, AND, OR, SLT -> "%s r%d, r%d, r%d".formatted(name, i.rd(), i.rs(), i.rt());
            case LOAD, STORE -> "%s r%d, [r%d%+d]".formatted(name, i.rd(), i.rs(), i.imm());
            case ADDI, BEQ, BNE -> "%s r%d, r%d, %d".formatted(name, i.rd(), i.rs(), i.imm());
        };
    }

    public static Result run(int[] program) {
        return run(program, Map.of(), Config.DEFAULT);
    }

    public static Result run(int[] program, Map<Integer, Integer> memory) {
        return run(program, memory, Config.DEFAULT);
    }

    /** Runs a program until halt; returns registers, memory, cycles and cache statistics. */
    public static Result run(int[] program, Map<Integer, Integer> memory, Config config) {
        Cache cache = new Cache(config.cacheLines(), config.lineWords());
        List<Instruction> code = Arrays.stream(program).mapToObj(Machine::decode).toList();
        short[] words = new short[1 << 16];
        memory.forEach((address, value) -> words[address & 0xFFFF] = value.shortValue());
        short[] registers = new short[8];
        List<Integer> trace = new ArrayList<>();
        int branches = 0;
        int pc = 0;
        while (true) {
            if (pc < 0 || pc >= code.size()) {
                throw new MachineException("pc " + pc + " is outside the program");
            }
            if (trace.size() == config.maxSteps()) {
                throw new MachineException("no halt after " + config.maxSteps() + " instructions");
            }
            Instruction i = code.get(pc);
            trace.add(pc++);
            if (i.op() == Op.HALT) {
                break;
            }
            short a = registers[i.rs()];
            short b = registers[i.rt()];
            switch (i.op()) {
                case ADD -> registers[i.rd()] = (short) (a + b);
                case ADDI -> registers[i.rd()] = (short) (a + i.imm());
                // ... the other instructions; a taken branch adds to pc and is counted
                case SUB -> registers[i.rd()] = (short) (a - b);
                case AND -> registers[i.rd()] = (short) (a & b);
                case OR -> registers[i.rd()] = (short) (a | b);
                case SLT -> registers[i.rd()] = (short) (a < b ? 1 : 0);
                case LI -> registers[i.rd()] = (short) i.imm();
                case LOAD -> registers[i.rd()] = words[cache.touch(a + i.imm() & 0xFFFF)];
                case STORE -> words[cache.touch(a + i.imm() & 0xFFFF)] = registers[i.rd()];
                default -> {
                    boolean equal = registers[i.rd()] == a;
                    if (i.op() == Op.JMP || equal == (i.op() == Op.BEQ)) {
                        pc += i.imm();
                        branches++;
                    }
                }
            }
            registers[0] = 0;
        }
        SortedMap<Integer, Integer> nonZero = new TreeMap<>();
        for (int address = 0; address < words.length; address++) {
            if (words[address] != 0) {
                nonZero.put(address, (int) words[address]);
            }
        }
        return new Result(
                IntStream.range(0, 8).mapToObj(r -> (int) registers[r]).toList(),
                nonZero,
                trace.size() + 2 * branches + cache.hits + 10 * cache.misses,
                trace.size(),
                cache.hits,
                cache.misses,
                trace);
    }

    private static int signExtend(int value, int bits) {
        return value << 32 - bits >> 32 - bits;
    }

    /** A direct-mapped cache: which memory line each slot holds, and how often that helped. */
    private static final class Cache {
        private final int[] lines;
        private final int lineWords;
        private int hits;
        private int misses;

        Cache(int cacheLines, int lineWords) {
            if (Integer.bitCount(cacheLines) != 1 || Integer.bitCount(lineWords) != 1 || cacheLines < 0 || lineWords < 0) {
                throw new IllegalArgumentException("the cache lines and the words of a line must be powers of two");
            }
            this.lines = new int[cacheLines];
            this.lineWords = lineWords;
            Arrays.fill(lines, -1);
        }

        /** Brings the line of an address into the cache, and returns the address. */
        int touch(int address) {
            int line = address / lineWords;
            int slot = line % lines.length;
            if (lines[slot] == line) {
                hits++;
            } else {
                misses++;
                lines[slot] = line;
            }
            return address;
        }
    }
}
