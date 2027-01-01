using Xunit;

namespace Dojo.Tests;

public class MachineGradingTests
{
    [Theory]
    [InlineData(0x0000, Op.Halt, 0, 0, 0, 0, "halt")]
    [InlineData(0x1298, Op.Add, 1, 2, 3, 0, "add r1, r2, r3")]
    [InlineData(0x2E38, Op.Sub, 7, 0, 7, 0, "sub r7, r0, r7")]
    [InlineData(0x5650, Op.Slt, 3, 1, 2, 0, "slt r3, r1, r2")]
    [InlineData(0x623D, Op.Addi, 1, 0, 0, -3, "addi r1, r0, -3")]
    [InlineData(0x621F, Op.Addi, 1, 0, 0, 31, "addi r1, r0, 31")]
    [InlineData(0x7738, Op.Li, 3, 0, 0, -200, "li r3, -200")]
    [InlineData(0x76FF, Op.Li, 3, 0, 0, 255, "li r3, 255")]
    [InlineData(0x8444, Op.Load, 2, 1, 0, 4, "load r2, [r1+4]")]
    [InlineData(0x9460, Op.Store, 2, 1, 0, -32, "store r2, [r1-32]")]
    [InlineData(0x9040, Op.Store, 0, 1, 0, 0, "store r0, [r1+0]")]
    [InlineData(0xA2BD, Op.Beq, 1, 2, 0, -3, "beq r1, r2, -3")]
    [InlineData(0xB005, Op.Bne, 0, 0, 0, 5, "bne r0, r0, 5")]
    [InlineData(0xCFFB, Op.Jmp, 0, 0, 0, -5, "jmp -5")]
    [InlineData(0xC7FF, Op.Jmp, 0, 0, 0, 2047, "jmp 2047")]
    // bits that the format ignores
    [InlineData(0x0FFF, Op.Halt, 0, 0, 0, 0, "halt")]
    [InlineData(0x1297, Op.Add, 1, 2, 2, 0, "add r1, r2, r2")]
    [InlineData(0x7FFF, Op.Li, 7, 0, 0, -1, "li r7, -1")]
    public void Decode_and_disassemble(int word, Op op, int rd, int rs, int rt, int imm, string text)
    {
        Assert.Equal(new Instruction(op, rd, rs, rt, imm), Machine.Decode((ushort)word));
        Assert.Equal(text, Machine.Disassemble((ushort)word));
    }

    [Theory]
    [InlineData(0xD000)]
    [InlineData(0xE123)]
    [InlineData(0xFFFF)]
    public void Decode_rejects_invalid_opcodes(int word) =>
        Assert.ThrowsAny<ArgumentException>(() => Machine.Decode((ushort)word));

    [Fact]
    public void Decode_matches_the_assembler_on_random_instructions()
    {
        var random = new Random(16);
        for (var round = 0; round < 500; round++)
        {
            var (rd, rs, rt, k) = (random.Next(8), random.Next(8), random.Next(8), random.Next(-32, 32));
            var line = (round % 5) switch
            {
                0 => $"add r{rd}, r{rs}, r{rt}",
                1 => $"or r{rd}, r{rs}, r{rt}",
                2 => $"addi r{rd}, r{rs}, {k}",
                3 => $"load r{rd}, [r{rs}{(k < 0 ? "" : "+")}{k}]",
                _ => $"bne r{rd}, r{rs}, {k}",
            };
            Assert.Equal(line, Machine.Disassemble(Assembler.Assemble(line)[0]));
        }
    }

    private const string Sum = """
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

    private static Result Run(string source, Dictionary<ushort, short>? memory = null) =>
        Machine.Run(Assembler.Assemble(source), memory);

    private static Dictionary<ushort, short> Words(int start, params short[] values) =>
        values.Index().ToDictionary(entry => (ushort)(start + entry.Index), entry => entry.Item);

    [Fact]
    public void Sum_of_an_array()
    {
        var result = Run(Sum, Words(100, 5, -3, 12, 7, 0, 1, 1, 2, 3, 100));
        Assert.Equal([0, 110, 0, 128, 100, 0, 0, 0], result.Registers);
        Assert.Equal(128, result.Memory[31]);
    }

    [Fact]
    public void Sum_counts_instructions_cycles_and_cache_use()
    {
        var result = Run(Sum, Words(100, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1));
        Assert.Equal(66, result.Instructions);
        // 10 loads over lines 25, 26, 27: 3 misses and 7 hits; the store to word 31 misses
        Assert.Equal((4, 7), (result.CacheMisses, result.CacheHits));
        // 66 base cycles + 11 taken branches × 2 + 4 misses × 10 + 7 hits × 1
        Assert.Equal(66 + 22 + 40 + 7, result.Cycles);
    }

    [Fact]
    public void Trace_lists_the_executed_pcs()
    {
        var result = Run("li r1, 1\nbne r1, r0, end\nli r2, 9\nend:\nhalt");
        Assert.Equal([0, 1, 3], result.Trace);
        Assert.Equal(0, result.Registers[2]);
    }

    [Fact]
    public void R0_is_always_zero()
    {
        var result = Run("li r0, 5\naddi r1, r0, 1\nadd r0, r1, r1\nload r0, [r0+9]\nadd r2, r0, r0\nhalt", Words(9, 7));
        Assert.Equal([0, 1, 0], result.Registers.Take(3));
    }

    [Fact]
    public void Arithmetic_wraps_at_16_bits()
    {
        var doublings = string.Concat(Enumerable.Repeat("add r1, r1, r1\n", 15));
        var result = Run($"li r1, 1\n{doublings}add r2, r1, r1\naddi r3, r1, -1\nhalt");
        Assert.Equal([0, -32768, 0, 32767], result.Registers.Take(4));
    }

    [Fact]
    public void Signed_comparisons_and_logic()
    {
        var result = Run("""
            li r1, -1
            li r2, 1
            slt r3, r1, r2
            slt r4, r2, r1
            and r5, r1, r2
            or r6, r0, r1
            sub r7, r2, r1
            halt
            """);
        Assert.Equal([1, 0, 1, -1, 2], result.Registers.Skip(3));
    }

    [Fact]
    public void Only_non_zero_words_are_returned_in_order()
    {
        var memory = Words(4, 1234, short.MinValue);
        var result = Run("li r1, -7\nstore r1, [r0+3]\nload r2, [r0+5]\nstore r0, [r0+4]\nhalt", memory);
        Assert.Equal(short.MinValue, result.Registers[2]);
        Assert.Equal([new(3, -7), new(5, short.MinValue)], result.Memory);
        Assert.Equal(1234, memory[4]);   // the caller's dictionary does not change
    }

    [Fact]
    public void Addresses_wrap_around_the_16_bit_space()
    {
        Assert.Equal([new(1, -1)], Run("li r1, -1\nstore r1, [r1+2]\nhalt").Memory);
        Assert.Equal([new(0xFFFF, 5)], Run("li r1, 5\nstore r1, [r0-1]\nhalt").Memory);
    }

    [Fact]
    public void Taken_branches_cost_two_extra_cycles()
    {
        Assert.Equal(3, Run("li r1, 1\nbeq r1, r0, 0\nhalt").Cycles);
        Assert.Equal(5, Run("li r1, 1\nbne r1, r0, 0\nhalt").Cycles);
        Assert.Equal(4, Run("jmp 0\nhalt").Cycles);
    }

    [Fact]
    public void Conflicting_addresses_miss_in_a_small_cache()
    {
        var program = Assembler.Assemble("""
                    li r1, 10
            loop:
                    load r2, [r0+0]
                    load r3, [r0+16]
                    addi r1, r1, -1
                    bne r1, r0, loop
                    halt
            """);
        var small = Machine.Run(program);
        Assert.Equal((0, 20), (small.CacheHits, small.CacheMisses));
        var big = Machine.Run(program, cacheLines: 8);
        Assert.Equal((18, 2), (big.CacheHits, big.CacheMisses));
        Assert.Equal(18 * 9, small.Cycles - big.Cycles);
    }

    [Theory]
    [InlineData(3, 4)]
    [InlineData(4, 0)]
    [InlineData(0, 4)]
    [InlineData(4, 6)]
    [InlineData(-4, 4)]
    public void The_shape_of_the_cache_is_validated(int cacheLines, int lineWords) =>
        Assert.ThrowsAny<ArgumentException>(() => Machine.Run([0], cacheLines: cacheLines, lineWords: lineWords));

    [Fact]
    public void Running_off_the_program_is_an_error()
    {
        Assert.Throws<MachineException>(() => Run("li r1, 1"));
        Assert.Throws<MachineException>(() => Run("jmp -3\nhalt"));
    }

    [Fact]
    public void A_program_that_does_not_halt_in_time_is_stopped()
    {
        Assert.Throws<MachineException>(() => Run("loop:\njmp loop\nhalt"));
        var threeSteps = Assembler.Assemble("li r1, 1\nli r2, 2\nhalt");
        Assert.Throws<MachineException>(() => Machine.Run(threeSteps, maxSteps: 2));
        Assert.Equal(3, Machine.Run(threeSteps, maxSteps: 3).Instructions);
    }

    [Fact]
    public void An_invalid_word_anywhere_is_rejected_before_running() =>
        Assert.ThrowsAny<ArgumentException>(() => Machine.Run([0x0000, 0xE000]));

    [Fact]
    public void Factorial_by_repeated_addition()
    {
        var result = Run("""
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
            """);
        Assert.Equal([new(0, 5040)], result.Memory);
        Assert.Equal(1, result.CacheMisses);
    }

    [Fact]
    public void Bubble_sort_in_memory()
    {
        var result = Run("""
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
            """, Words(64, 9, -4, 300, 0, 7, -255, 12, 1));
        var sorted = Enumerable.Range(64, 8).Select(address => result.Memory.GetValueOrDefault((ushort)address));
        Assert.Equal([-255, -4, 0, 1, 7, 9, 12, 300], sorted);
    }
}
