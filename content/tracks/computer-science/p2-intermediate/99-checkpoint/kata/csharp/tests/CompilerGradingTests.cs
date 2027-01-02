using System.Diagnostics;
using Xunit;

namespace Dojo.Tests;

public class CompilerGradingTests
{
    /// <summary>Bytecode from a text such as "Push 1, Print".</summary>
    private static Instr[] Code(string text) =>
    [
        .. text.Split(',', StringSplitOptions.RemoveEmptyEntries | StringSplitOptions.TrimEntries)
            .Select(part => part.Split(' '))
            .Select(part => new Instr(Enum.Parse<Op>(part[0]), part.Length > 1 ? long.Parse(part[1]) : 0)),
    ];

    private static IReadOnlyList<long> Out(string program) => Vm.Run(Compiler.Compile(program));

    // ---- bytecode -------------------------------------------------------------------------

    [Theory]
    [InlineData("print 7 - 2 - 1", "Push 7, Push 2, Sub, Push 1, Sub, Print")]
    [InlineData("print (1 + 2) * 3", "Push 1, Push 2, Add, Push 3, Mul, Print")]
    [InlineData("print --4 % 3", "Push 4, Neg, Neg, Push 3, Mod, Print")]
    [InlineData(
        "let x = 5; let y = 6\nx = y - x; print x",
        "Push 5, Store 0, Push 6, Store 1, Load 1, Load 0, Sub, Store 0, Load 0, Print")]
    [InlineData("print 1 + 2 <= 3 * 4", "Push 1, Push 2, Add, Push 3, Push 4, Mul, Le, Print")]
    [InlineData(
        "let i = 0\nwhile i < 3 {\n  print i\n  i = i + 1\n}\n",
        "Push 0, Store 0, Load 0, Push 3, Lt, JumpIfZero 13, Load 0, Print, Load 0, Push 1, Add, Store 0, Jump 2")]
    [InlineData(
        "if 1 { print 10 } else { print 20 }",
        "Push 1, JumpIfZero 5, Push 10, Print, Jump 7, Push 20, Print")]
    [InlineData("if 0 { print 10 }\nprint 30", "Push 0, JumpIfZero 4, Push 10, Print, Push 30, Print")]
    [InlineData("", "")]
    [InlineData("\n\n  # just a comment\n;;\n", "")]
    [InlineData("print 1 # one\n", "Push 1, Print")]
    [InlineData("print 9223372036854775807", "Push 9223372036854775807, Print")]
    public void Bytecode(string source, string expected) => Assert.Equal<Instr>(Code(expected), Compiler.Compile(source));

    [Theory]
    [InlineData("<", "Lt")]
    [InlineData("<=", "Le")]
    [InlineData(">", "Gt")]
    [InlineData(">=", "Ge")]
    [InlineData("==", "Eq")]
    [InlineData("!=", "Ne")]
    public void Comparisons_compile_to_one_instruction_each(string symbol, string op) =>
        Assert.Equal<Instr>(Code($"Push 1, Push 2, {op}, Print"), Compiler.Compile($"print 1 {symbol} 2"));

    // ---- running --------------------------------------------------------------------------

    [Fact]
    public void Division_truncates_towards_zero() =>
        Assert.Equal([-3, -1, 3, 1, -3], Out("print -7 / 2; print -7 % 2; print 7 / 2; print 7 % -2; print 7 / -2"));

    [Fact]
    public void Arithmetic_wraps_at_64_bits()
    {
        Assert.Equal(
            [4_000_000_000, long.MinValue, long.MaxValue],
            Out($"print 2000000000 * 2; print {long.MaxValue} + 1; print -{long.MaxValue} - 2"));
        Assert.Equal(
            [long.MinValue, long.MinValue, 0, long.MinValue],
            Out($"let min = -{long.MaxValue} - 1; print -min; print min / -1; print min % -1; print min * -1"));
    }

    [Fact]
    public void Comparisons_produce_one_or_zero() =>
        Assert.Equal(
            [1, 0, 1, 1, 0, 1, 1],
            Out("print 1 < 2; print 2 < 1; print 2 <= 2; print 3 > 2; print 3 >= 4; print 5 == 5; print 5 != 6"));

    [Fact]
    public void Else_if_chains()
    {
        var program = """
            let n = 0
            while n < 4 {
                if n == 0 { print 100 } else if n == 1 { print 200 } else { print n }
                n = n + 1
            }
            """;
        Assert.Equal([100, 200, 2, 3], Out(program));
    }

    [Fact]
    public void Fibonacci()
    {
        // `let t` inside the loop body is compiled once, so it is fine to run it many times
        var program = """
            let a = 0
            let b = 1
            let n = 0
            while n < 10 {
                print a
                let t = 0
                t = a + b; a = b; b = t
                n = n + 1
            }
            """;
        Assert.Equal([0, 1, 1, 2, 3, 5, 8, 13, 21, 34], Out(program));
    }

    [Fact]
    public void Euclid_gcd_and_nested_loops()
    {
        var gcd = """
            let a = 1071
            let b = 462
            while b != 0 { let t = b; b = a % b; a = t }
            print a
            """;
        Assert.Equal([21], Out(gcd));
        var primes = """
            let n = 2
            while n < 30 {
                let d = 2
                let prime = 1
                while d * d <= n {
                    if n % d == 0 { prime = 0 }
                    d = d + 1
                }
                if prime { print n }
                n = n + 1
            }
            """;
        Assert.Equal([2, 3, 5, 7, 11, 13, 17, 19, 23, 29], Out(primes));
    }

    // ---- errors ---------------------------------------------------------------------------

    [Theory]
    [InlineData("print x", 1)]
    [InlineData("let a = 1\nprint a + b", 2)]
    [InlineData("let a = 1\n\nlet a = 2", 3)]
    [InlineData("let x = x + 1", 1)]
    [InlineData("y = 3", 1)]
    [InlineData("print (1 + 2", 1)]
    [InlineData("print 1 +\nprint 2", 1)]
    [InlineData("while 1 { print 1", 1)]
    [InlineData("if 1 { print 1 }\nelse { print 2 }", 2)]
    [InlineData("print 1 2", 1)]
    [InlineData("let = 4", 1)]
    [InlineData("print 1 < 2 < 3", 1)]
    [InlineData("\n\nprint 1 & 2", 3)]
    [InlineData("print 9223372036854775808", 1)]
    [InlineData("let print = 1", 1)]
    [InlineData("}", 1)]
    public void Compile_errors_report_the_line(string source, int line)
    {
        var error = Assert.Throws<CompileException>(() => Compiler.Compile(source));
        Assert.Equal(line, error.Line);
        Assert.StartsWith($"line {line}: ", error.Message);
    }

    [Theory]
    [InlineData("let z = 0\nprint 1 / z")]
    [InlineData("print 5 % (2 - 2)")]
    public void Division_by_zero_is_a_vm_error(string program) => Assert.Throws<VmException>(() => Out(program));

    [Fact]
    public void Endless_loops_hit_the_step_limit()
    {
        var endless = Compiler.Compile("while 1 { }");
        Assert.Throws<VmException>(() => Vm.Run(endless, 1_000));
        Assert.Equal([1], Vm.Run(Code("Push 1, Print"), 2));
        Assert.Throws<VmException>(() => Vm.Run(Code("Push 1, Print"), 1));
    }

    [Theory]
    [InlineData("Add")]
    [InlineData("Push 1, Add")]
    [InlineData("Print")]
    [InlineData("Store 0")]
    [InlineData("Neg")]
    [InlineData("Jump 5")]
    [InlineData("Push 0, JumpIfZero -1")]
    public void The_machine_rejects_broken_bytecode(string broken) =>
        Assert.Throws<VmException>(() => Vm.Run(Code(broken)));

    [Fact]
    public void Handwritten_bytecode_runs()
    {
        Assert.Empty(Vm.Run(Code("Jump 1")));
        var countdown = Code(
            "Push 3, Store 0, Load 0, JumpIfZero 11, Load 0, Print, Load 0, Push 1, Sub, Store 0, Jump 2");
        Assert.Equal([3, 2, 1], Vm.Run(countdown));
    }

    /// <summary>The text of a random expression and its value.</summary>
    private static (string Text, long Value) RandomExpression(Random random, int depth)
    {
        if (depth == 0 || random.Next(4) == 0)
        {
            var n = random.Next(50);
            return ($"{n}", n);
        }
        var kind = random.Next(5);
        var (left, a) = RandomExpression(random, depth - 1);
        if (kind == 0)
        {
            return ($"-({left})", -a);
        }
        var (right, b) = RandomExpression(random, depth - 1);
        return kind switch
        {
            1 => ($"({left} + {right})", a + b),
            2 => ($"({left} - {right})", a - b),
            3 => ($"({left} * {right})", a * b),
            _ => ($"({left} < {right})", a < b ? 1 : 0),
        };
    }

    [Fact]
    public void Random_expressions_match_csharp()
    {
        var random = new Random(64);
        for (var round = 0; round < 500; round++)
        {
            var (text, value) = RandomExpression(random, 4);
            Assert.Equal([value], Out($"print {text}"));
        }
    }

    [Fact]
    public void A_long_loop_runs_quickly()
    {
        var program = """
            let i = 0
            let sum = 0
            while i < 1000000 { sum = sum + i % 7; i = i + 1 }
            print sum
            """;
        var watch = Stopwatch.StartNew();
        Assert.Equal([Enumerable.Range(0, 1_000_000).Sum(k => (long)(k % 7))], Out(program));
        Assert.InRange(watch.Elapsed.TotalSeconds, 0, 10);
    }
}
