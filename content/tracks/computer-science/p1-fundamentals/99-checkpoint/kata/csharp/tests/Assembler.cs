using System.Text.RegularExpressions;

namespace Dojo.Tests;

/// <summary>A small assembler for the tests: one instruction per line, "label:" lines, "#" comments.</summary>
internal static class Assembler
{
    public static ushort[] Assemble(string source)
    {
        var labels = new Dictionary<string, int>();
        var code = new List<string[]>();
        foreach (var raw in source.Split('\n'))
        {
            var line = raw.Split('#')[0].Trim();
            if (line.EndsWith(':'))
            {
                labels[line[..^1]] = code.Count;
            }
            else if (line != "")
            {
                code.Add([.. Regex.Matches(line, "[a-z]+[0-9]*|[+-]?[0-9]+").Select(match => match.Value)]);
            }
        }
        return [.. code.Select((parts, pc) => (ushort)Encode(parts, pc))];

        int Encode(string[] parts, int pc)
        {
            var op = Enum.Parse<Op>(parts[0], ignoreCase: true);
            return (int)op << 12 | op switch
            {
                Op.Halt => 0,
                Op.Jmp => Immediate(parts[1], pc, 12),
                Op.Li => Register(parts[1]) << 9 | Immediate(parts[2], pc, 9),
                <= Op.Slt => Register(parts[1]) << 9 | Register(parts[2]) << 6 | Register(parts[3]) << 3,
                _ => Register(parts[1]) << 9 | Register(parts[2]) << 6 | Immediate(parts[3], pc, 6),
            };
        }

        int Immediate(string text, int pc, int bits)
        {
            var value = labels.TryGetValue(text, out var target) ? target - (pc + 1) : int.Parse(text);
            var limit = 1 << (bits - 1);
            return value >= -limit && value < limit
                ? value & ((1 << bits) - 1)
                : throw new InvalidOperationException($"{text} does not fit in {bits} bits");
        }
    }

    private static int Register(string text) => int.Parse(text[1..]);
}
