package dojo;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.regex.MatchResult;
import java.util.regex.Pattern;
import java.util.stream.IntStream;

/** A small assembler for the tests: one instruction per line, {@code label:} lines, {@code #} comments. */
final class Assembler {
    private static final Pattern PART = Pattern.compile("[a-z]+[0-9]*|[+-]?[0-9]+");

    private Assembler() {}

    static int[] assemble(String source) {
        Map<String, Integer> labels = new HashMap<>();
        List<List<String>> code = new ArrayList<>();
        for (String raw : source.split("\n")) {
            String line = raw.replaceFirst("#.*", "").strip();
            if (line.endsWith(":")) {
                labels.put(line.substring(0, line.length() - 1), code.size());
            } else if (!line.isEmpty()) {
                code.add(PART.matcher(line).results().map(MatchResult::group).toList());
            }
        }
        return IntStream.range(0, code.size()).map(pc -> encode(code.get(pc), pc, labels)).toArray();
    }

    private static int encode(List<String> parts, int pc, Map<String, Integer> labels) {
        Op op = Op.valueOf(parts.getFirst().toUpperCase(Locale.ROOT));
        int opcode = op.ordinal() << 12;
        return switch (op) {
            case HALT -> opcode;
            case JMP -> opcode | immediate(parts.get(1), pc, labels, 12);
            case LI -> opcode | register(parts.get(1)) << 9 | immediate(parts.get(2), pc, labels, 9);
            case ADD, SUB, AND, OR, SLT ->
                    opcode | register(parts.get(1)) << 9 | register(parts.get(2)) << 6 | register(parts.get(3)) << 3;
            default -> opcode | register(parts.get(1)) << 9 | register(parts.get(2)) << 6 | immediate(parts.get(3), pc, labels, 6);
        };
    }

    private static int register(String text) {
        return Integer.parseInt(text.substring(1));
    }

    private static int immediate(String text, int pc, Map<String, Integer> labels, int bits) {
        int value = labels.containsKey(text) ? labels.get(text) - (pc + 1) : Integer.parseInt(text);
        int limit = 1 << bits - 1;
        if (value < -limit || value >= limit) {
            throw new IllegalStateException(text + " does not fit in " + bits + " bits");
        }
        return value & (1 << bits) - 1;
    }
}
