using System.Numerics;

namespace Dojo;

/// <summary>A toy 16-bit load-store machine with a direct-mapped data cache and a cycle count.</summary>
public static class Machine
{
    /// <summary>Splits a 16-bit instruction word into its fields.</summary>
    public static Instruction Decode(ushort word)
    {
        var op = (Op)(word >> 12);
        var rd = word >> 9 & 7;
        var rs = word >> 6 & 7;
        return op switch
        {
            Op.Halt => new Instruction(op),
            Op.Jmp => new Instruction(op, Imm: SignExtend(word, 12)),
            Op.Li => new Instruction(op, rd, Imm: SignExtend(word, 9)),
            <= Op.Slt => new Instruction(op, rd, rs, word >> 3 & 7),
            < Op.Jmp => new Instruction(op, rd, rs, Imm: SignExtend(word, 6)),
            _ => throw new ArgumentException($"invalid opcode {word >> 12} in 0x{word:X4}", nameof(word)),
        };
    }

    /// <summary>The assembly text of one instruction word.</summary>
    public static string Disassemble(ushort word)
    {
        var (op, rd, rs, rt, imm) = Decode(word);
        var name = op.ToString().ToLowerInvariant();
        return op switch
        {
            Op.Halt => name,
            Op.Jmp => $"{name} {imm}",
            Op.Li => $"{name} r{rd}, {imm}",
            Op.Load or Op.Store => $"{name} r{rd}, [r{rs}{imm:+0;-0;+0}]",
            Op.Addi or Op.Beq or Op.Bne => $"{name} r{rd}, r{rs}, {imm}",
            _ => $"{name} r{rd}, r{rs}, r{rt}",
        };
    }

    /// <summary>Runs a program until halt; returns registers, memory, cycles and cache statistics.</summary>
    public static Result Run(
        IReadOnlyList<ushort> program,
        IReadOnlyDictionary<ushort, short>? memory = null,
        int cacheLines = 4,
        int lineWords = 4,
        int maxSteps = 100_000)
    {
        if (!BitOperations.IsPow2(cacheLines) || !BitOperations.IsPow2(lineWords))
        {
            throw new ArgumentException("the cache lines and the words of a line must be powers of two");
        }
        Instruction[] code = [.. program.Select(Decode)];
        var words = new short[1 << 16];
        foreach (var (address, value) in memory ?? new Dictionary<ushort, short>())
        {
            words[address] = value;
        }
        var registers = new short[8];
        var slots = new int[cacheLines];
        Array.Fill(slots, -1);
        var trace = new List<int>();
        int cycles = 0, hits = 0, misses = 0;

        var pc = 0;
        while (true)
        {
            if (pc < 0 || pc >= code.Length)
            {
                throw new MachineException($"pc {pc} is outside the program");
            }
            if (trace.Count == maxSteps)
            {
                throw new MachineException($"no halt after {maxSteps} instructions");
            }
            var (op, rd, rs, rt, imm) = code[pc];
            trace.Add(pc);
            cycles++;
            pc++;
            if (op == Op.Halt)
            {
                break;
            }
            var (a, b) = (registers[rs], registers[rt]);
            switch (op)
            {
                case Op.Add: registers[rd] = (short)(a + b); break;
                case Op.Addi: registers[rd] = (short)(a + imm); break;
                // ... the other instructions; a taken branch adds imm to pc and 2 to cycles
                case Op.Sub: registers[rd] = (short)(a - b); break;
                case Op.And: registers[rd] = (short)(a & b); break;
                case Op.Or: registers[rd] = (short)(a | b); break;
                case Op.Slt: registers[rd] = (short)(a < b ? 1 : 0); break;
                case Op.Li: registers[rd] = (short)imm; break;
                case Op.Load: registers[rd] = Cell(a + imm); break;
                case Op.Store: Cell(a + imm) = registers[rd]; break;
                case Op.Jmp:
                case Op.Beq when registers[rd] == a:
                case Op.Bne when registers[rd] != a:
                    pc += imm;
                    cycles += 2;
                    break;
            }
            registers[0] = 0;
        }

        var nonZero = new SortedDictionary<ushort, short>();
        for (var address = 0; address < words.Length; address++)
        {
            if (words[address] != 0)
            {
                nonZero[(ushort)address] = words[address];
            }
        }
        return new Result(registers, nonZero, cycles, trace.Count, hits, misses, trace);

        // The word at an address, after its line went through the cache.
        ref short Cell(int address)
        {
            var wrapped = (ushort)address;
            var line = wrapped / lineWords;
            ref var slot = ref slots[line % cacheLines];
            if (slot == line)
            {
                hits++;
                cycles += 1;
            }
            else
            {
                misses++;
                cycles += 10;
                slot = line;
            }
            return ref words[wrapped];
        }
    }

    private static int SignExtend(int value, int bits) => value << (32 - bits) >> (32 - bits);
}
