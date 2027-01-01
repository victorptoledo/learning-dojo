package dojo;

import static dojo.Assembler.assemble;
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

import java.util.List;
import java.util.Map;
import java.util.Random;
import java.util.stream.Collectors;
import java.util.stream.IntStream;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.CsvSource;
import org.junit.jupiter.params.provider.ValueSource;

class MachineGradingTest {
    // ---- decode and disassemble -------------------------------------------------------------

    @ParameterizedTest
    @CsvSource(delimiter = ';', value = {
        "0x0000; HALT; 0; 0; 0; 0; halt",
        "0x1298; ADD; 1; 2; 3; 0; add r1, r2, r3",
        "0x2E38; SUB; 7; 0; 7; 0; sub r7, r0, r7",
        "0x5650; SLT; 3; 1; 2; 0; slt r3, r1, r2",
        "0x623D; ADDI; 1; 0; 0; -3; addi r1, r0, -3",
        "0x621F; ADDI; 1; 0; 0; 31; addi r1, r0, 31",
        "0x7738; LI; 3; 0; 0; -200; li r3, -200",
        "0x76FF; LI; 3; 0; 0; 255; li r3, 255",
        "0x8444; LOAD; 2; 1; 0; 4; load r2, [r1+4]",
        "0x9460; STORE; 2; 1; 0; -32; store r2, [r1-32]",
        "0x9040; STORE; 0; 1; 0; 0; store r0, [r1+0]",
        "0xA2BD; BEQ; 1; 2; 0; -3; beq r1, r2, -3",
        "0xB005; BNE; 0; 0; 0; 5; bne r0, r0, 5",
        "0xCFFB; JMP; 0; 0; 0; -5; jmp -5",
        "0xC7FF; JMP; 0; 0; 0; 2047; jmp 2047",
        // bits that the format ignores
        "0x0FFF; HALT; 0; 0; 0; 0; halt",
        "0x1297; ADD; 1; 2; 2; 0; add r1, r2, r2",
        "0x7FFF; LI; 7; 0; 0; -1; li r7, -1",
    })
    void decode_and_disassemble(int word, Op op, int rd, int rs, int rt, int imm, String text) {
        assertEquals(new Instruction(op, rd, rs, rt, imm), Machine.decode(word));
        assertEquals(text, Machine.disassemble(word));
    }

    @ParameterizedTest
    @ValueSource(ints = {0xD000, 0xE123, 0xFFFF, -1, 0x10000, 0x11298, Integer.MIN_VALUE})
    void decode_rejects_bad_words(int word) {
        assertThrows(IllegalArgumentException.class, () -> Machine.decode(word));
    }

    @Test
    void decode_matches_the_assembler_on_random_instructions() {
        Random random = new Random(16);
        for (int round = 0; round < 500; round++) {
            int rd = random.nextInt(8), rs = random.nextInt(8), rt = random.nextInt(8), k = random.nextInt(-32, 32);
            String line = switch (round % 5) {
                case 0 -> "add r%d, r%d, r%d".formatted(rd, rs, rt);
                case 1 -> "or r%d, r%d, r%d".formatted(rd, rs, rt);
                case 2 -> "addi r%d, r%d, %d".formatted(rd, rs, k);
                case 3 -> "load r%d, [r%d%+d]".formatted(rd, rs, k);
                default -> "bne r%d, r%d, %d".formatted(rd, rs, k);
            };
            assertEquals(line, Machine.disassemble(assemble(line)[0]));
        }
    }

    // ---- running programs -------------------------------------------------------------------

    private static final String SUM = """
                    li r1, 100        # pointer to the array
                    li r2, 10         # count
                    li r3, 0          # sum
            loop:
                    beq r2, r0, done
                    load r4, [r1+0]
                    add r3, r3, r4
                    addi r1, r1, 1
                    addi r2, r2, -1
                    jmp loop
            done:
                    store r3, [r0+31]
                    halt
            """;

    private static Map<Integer, Integer> array(int base, int... values) {
        return IntStream.range(0, values.length).boxed().collect(Collectors.toMap(i -> base + i, i -> values[i]));
    }

    @Test
    void sum_of_an_array() {
        Result result = Machine.run(assemble(SUM), array(100, 5, -3, 12, 7, 0, 1, 1, 2, 3, 100));
        assertEquals(List.of(0, 110, 0, 128, 100, 0, 0, 0), result.registers());
        assertEquals(128, result.memory().get(31));
    }

    @Test
    void sum_counts_instructions_cycles_and_cache_use() {
        Result result = Machine.run(assemble(SUM), array(100, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1));
        assertEquals(66, result.instructions());
        // 10 loads over lines 25, 26, 27: 3 misses and 7 hits; the store to word 31 misses
        assertEquals(4, result.cacheMisses());
        assertEquals(7, result.cacheHits());
        // 66 base cycles + 11 taken branches × 2 + 4 misses × 10 + 7 hits × 1
        assertEquals(66 + 22 + 40 + 7, result.cycles());
    }

    @Test
    void trace_lists_the_executed_pcs() {
        Result result = Machine.run(assemble("li r1, 1\nbne r1, r0, end\nli r2, 9\nend:\nhalt"));
        assertEquals(List.of(0, 1, 3), result.trace());
        assertEquals(0, result.registers().get(2));
    }

    @Test
    void r0_is_always_zero() {
        Result result = Machine.run(assemble("li r0, 5\naddi r1, r0, 1\nadd r0, r1, r1\nload r0, [r0+9]\nadd r2, r0, r0\nhalt"), Map.of(9, 7));
        assertEquals(List.of(0, 1, 0), result.registers().subList(0, 3));
    }

    @Test
    void arithmetic_wraps_at_16_bits() {
        String program = "li r1, 1\n" + "add r1, r1, r1\n".repeat(15) + "add r2, r1, r1\naddi r3, r1, -1\nhalt";
        assertEquals(List.of(-32768, 0, 32767), Machine.run(assemble(program)).registers().subList(1, 4));
    }

    @Test
    void signed_comparisons_and_logic() {
        Result result = Machine.run(assemble("""
                li r1, -1
                li r2, 1
                slt r3, r1, r2
                slt r4, r2, r1
                and r5, r1, r2
                or r6, r0, r1
                sub r7, r2, r1
                halt
                """));
        assertEquals(List.of(1, 0, 1, -1, 2), result.registers().subList(3, 8));
    }

    @Test
    void memory_values_wrap_and_only_non_zero_words_are_returned() {
        int[] program = assemble("li r1, -7\nstore r1, [r0+3]\nload r2, [r0+5]\nstore r0, [r0+4]\nhalt");
        Result result = Machine.run(program, Map.of(4, 70000, 5, 0x8000));
        assertEquals(-32768, result.registers().get(2));
        assertEquals(Map.of(3, -7, 5, -32768), result.memory());
    }

    @Test
    void addresses_wrap_around_the_16_bit_space() {
        assertEquals(Map.of(1, -1), Machine.run(assemble("li r1, -1\nstore r1, [r1+2]\nhalt")).memory());
        assertEquals(Map.of(0xFFFF, 5), Machine.run(assemble("li r1, 5\nstore r1, [r0-1]\nhalt")).memory());
    }

    @Test
    void taken_branches_cost_two_extra_cycles() {
        assertEquals(3, Machine.run(assemble("li r1, 1\nbeq r1, r0, 0\nhalt")).cycles());
        assertEquals(5, Machine.run(assemble("li r1, 1\nbne r1, r0, 0\nhalt")).cycles());
        assertEquals(4, Machine.run(assemble("jmp 0\nhalt")).cycles());
    }

    @Test
    void conflicting_addresses_miss_in_a_small_cache() {
        int[] program = assemble("""
                        li r1, 10
                loop:
                        load r2, [r0+0]
                        load r3, [r0+16]
                        addi r1, r1, -1
                        bne r1, r0, loop
                        halt
                """);
        Result small = Machine.run(program, Map.of(), new Config(4, 4, 1000));
        assertEquals(List.of(0, 20), List.of(small.cacheHits(), small.cacheMisses()));
        Result big = Machine.run(program, Map.of(), new Config(8, 4, 1000));
        assertEquals(List.of(18, 2), List.of(big.cacheHits(), big.cacheMisses()));
        assertEquals(18 * 9, small.cycles() - big.cycles());
    }

    @ParameterizedTest
    @CsvSource({"3, 4", "4, 0", "0, 4", "4, 6", "-4, 4"})
    void the_shape_of_the_cache_is_validated(int cacheLines, int lineWords) {
        assertThrows(IllegalArgumentException.class, () -> Machine.run(new int[] {0}, Map.of(), new Config(cacheLines, lineWords, 10)));
    }

    @Test
    void running_off_the_program_is_an_error() {
        assertThrows(MachineException.class, () -> Machine.run(assemble("li r1, 1")));
        assertThrows(MachineException.class, () -> Machine.run(assemble("jmp -3\nhalt")));
    }

    @Test
    void a_program_that_does_not_halt_in_time_is_stopped() {
        assertThrows(MachineException.class, () -> Machine.run(assemble("loop:\njmp loop\nhalt")));
        int[] threeSteps = assemble("li r1, 1\nli r2, 2\nhalt");
        assertThrows(MachineException.class, () -> Machine.run(threeSteps, Map.of(), new Config(4, 4, 2)));
        assertEquals(3, Machine.run(threeSteps, Map.of(), new Config(4, 4, 3)).instructions());
    }

    @Test
    void an_invalid_word_anywhere_is_rejected_before_running() {
        assertThrows(IllegalArgumentException.class, () -> Machine.run(new int[] {0x0000, 0xE000}));
    }

    @Test
    void factorial_by_repeated_addition() {
        Result result = Machine.run(assemble("""
                        li r1, 7            # n
                        li r2, 1            # result
                outer:
                        beq r1, r0, done
                        li r3, 0            # product = result * n by repeated addition
                        or r4, r1, r0       # counter = n
                inner:
                        add r3, r3, r2
                        addi r4, r4, -1
                        bne r4, r0, inner
                        or r2, r3, r0
                        addi r1, r1, -1
                        jmp outer
                done:
                        store r2, [r0+0]
                        halt
                """));
        assertEquals(Map.of(0, 5040), result.memory());
        assertEquals(1, result.cacheMisses());
    }

    @Test
    void bubble_sort_in_memory() {
        int[] program = assemble("""
                        li r7, 8           # n
                pass:
                        li r6, 0           # swapped = false
                        li r1, 64          # i = base
                        addi r5, r7, -1    # comparisons left
                step:
                        beq r5, r0, check
                        load r2, [r1+0]
                        load r3, [r1+1]
                        slt r4, r3, r2
                        beq r4, r0, next
                        store r3, [r1+0]
                        store r2, [r1+1]
                        li r6, 1
                next:
                        addi r1, r1, 1
                        addi r5, r5, -1
                        jmp step
                check:
                        bne r6, r0, pass
                        halt
                """);
        Result result = Machine.run(program, array(64, 9, -4, 300, 0, 7, -255, 12, 1));
        List<Integer> sorted = IntStream.range(64, 72).mapToObj(address -> result.memory().getOrDefault(address, 0)).toList();
        assertEquals(List.of(-255, -4, 0, 1, 7, 9, 12, 300), sorted);
    }
}
