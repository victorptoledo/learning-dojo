using System.Globalization;
using Xunit;

namespace Dojo.Tests;

public class ExprGradingTests
{
    private static double Value(string source, params (string Name, double Value)[] env) =>
        Expr.Evaluate(Expr.Parse(source), env.ToDictionary(entry => entry.Name, entry => entry.Value));

    /// <summary>Tokens as "Kind text@pos", in one line.</summary>
    private static string Tokens(string source) =>
        string.Join("  ", Expr.Tokenize(source).Select(token => $"{token.Kind} {token.Text}@{token.Pos}"));

    [Fact]
    public void Tokens_have_kinds_texts_and_positions()
    {
        Assert.Equal(
            "Ident max@2  Op (@5  Ident a_1@6  Op ,@9  Number 3.25@11  Op )@15  Op ^@16  Number 2@17  Eof @19",
            Tokens("  max(a_1, 3.25)^2 "));
        Assert.Equal("Number 10@0  Number 2.5@3  Number 7@8  Eof @9", Tokens("10 2.5\t\n7"));
    }

    [Fact]
    public void Empty_input_is_just_the_end()
    {
        Assert.Equal("Eof @0", Tokens(""));
        Assert.Equal("Eof @3", Tokens("   "));
    }

    [Theory]
    [InlineData("3.", 1)]
    [InlineData("1.2.3", 3)]
    [InlineData(".5", 0)]
    [InlineData("1 & 2", 2)]
    [InlineData("a = 1", 2)]
    [InlineData("x#", 1)]
    [InlineData("é", 0)]
    [InlineData("aé", 1)]
    [InlineData("٣", 0)]
    public void Unknown_characters_are_rejected_with_their_position(string source, int pos) =>
        Assert.Equal(pos, Assert.Throws<ParseException>(() => Expr.Tokenize(source)).Pos);

    [Theory]
    [InlineData("42", "42")]
    [InlineData("2.5", "2.5")]
    [InlineData("2.0", "2")]
    [InlineData("x", "x")]
    [InlineData("1 + 2 * 3", "(+ 1 (* 2 3))")]
    [InlineData("(1 + 2) * 3", "(* (+ 1 2) 3)")]
    [InlineData("a - b - c", "(- (- a b) c)")]
    [InlineData("a / b * c % d", "(% (* (/ a b) c) d)")]
    [InlineData("2 ^ 3 ^ 2", "(^ 2 (^ 3 2))")]
    [InlineData("a - b - c * 2 ^ 3 ^ 2", "(- (- a b) (* c (^ 2 (^ 3 2))))")]
    [InlineData("-x", "(neg x)")]
    [InlineData("--x", "(neg (neg x))")]
    [InlineData("-2 ^ 2", "(neg (^ 2 2))")]
    [InlineData("2 ^ -1", "(^ 2 (neg 1))")]
    [InlineData("2 * -3", "(* 2 (neg 3))")]
    [InlineData("1 - -1", "(- 1 (neg 1))")]
    [InlineData("f()", "(call f)")]
    [InlineData("max(a, b + 1, 3)", "(call max a (+ b 1) 3)")]
    [InlineData("max(1, min(2, 3)) ^ 2", "(^ (call max 1 (call min 2 3)) 2)")]
    [InlineData("((((x))))", "x")]
    public void Trees(string source, string expected) => Assert.Equal(expected, Expr.ToSexpr(Expr.Parse(source)));

    [Fact]
    public void Parse_builds_the_node_records()
    {
        var sum = Assert.IsType<Binary>(Expr.Parse("-f(x) + 2.0"));
        Assert.Equal(('+', new Num(2)), (sum.Op, sum.Right));
        var call = Assert.IsType<Call>(Assert.IsType<Neg>(sum.Left).Operand);
        Assert.Equal(("f", new Var("x")), (call.Name, Assert.Single(call.Args)));
    }

    [Fact]
    public void Numbers_do_not_depend_on_the_culture()
    {
        var before = CultureInfo.CurrentCulture;
        try
        {
            CultureInfo.CurrentCulture = new CultureInfo("")
            {
                NumberFormat = { NumberDecimalSeparator = ",", NumberGroupSeparator = "." },
            };
            Assert.Equal(2.5, Value("2.5"));
            Assert.Equal("2.5", Expr.ToSexpr(new Num(2.5)));
        }
        finally
        {
            CultureInfo.CurrentCulture = before;
        }
    }

    [Fact]
    public void Deep_nesting()
    {
        Assert.Equal(new Num(1), Expr.Parse(new string('(', 100) + "1" + new string(')', 100)));
        Assert.Equal(300, Value(string.Join(" + ", Enumerable.Repeat("1", 300))));
    }

    [Theory]
    [InlineData("", 0)]
    [InlineData("1 +", 3)]
    [InlineData("(1 + 2", 6)]
    [InlineData("1 + 2)", 5)]
    [InlineData("1 2", 2)]
    [InlineData("* 3", 0)]
    [InlineData("f(1,)", 4)]
    [InlineData("f(1 2)", 4)]
    [InlineData("x y", 2)]
    [InlineData("()", 1)]
    [InlineData("2 ^", 3)]
    public void Syntax_errors_point_at_the_offending_token(string source, int pos)
    {
        var error = Assert.Throws<ParseException>(() => Expr.Parse(source));
        Assert.Equal(pos, error.Pos);
        Assert.EndsWith($"at position {pos}", error.Message);
    }

    [Fact]
    public void Evaluate_does_the_arithmetic()
    {
        Assert.Equal(-505, Value("a - b - c * 2 ^ 3 ^ 2", ("a", 10), ("b", 3), ("c", 1)));
        Assert.Equal(3.5, Value("7 / 2"));
        Assert.Equal(1, Value("7 % 3"));
        Assert.Equal(-1, Value("-7 % 3"));
        Assert.Equal(-4, Value("-2 ^ 2"));
        Assert.Equal(0.5, Value("2 ^ -1"));
        Assert.Equal(0.1 + 0.2, Value("0.1 + 0.2"));
        Assert.Equal(3, Expr.Evaluate(Expr.Parse("1 + 2")));
    }

    [Fact]
    public void Evaluate_calls_functions()
    {
        Assert.Equal(9, Value("max(1, x, 3)", ("x", 9)));
        Assert.Equal(7, Value("min(4, 2) + abs(-5)"));
        Assert.Equal(4, Value("sqrt(16)"));
    }

    [Theory]
    [InlineData("y + 1")]
    [InlineData("nope(1)")]
    [InlineData("1 / 0")]
    [InlineData("5 % (2 - 2)")]
    [InlineData("0 ^ -1")]
    [InlineData("sqrt(-1)")]
    [InlineData("min()")]
    [InlineData("abs(1, 2)")]
    [InlineData("max")]
    public void Evaluation_errors(string source) => Assert.Throws<EvalException>(() => Value(source, ("x", 1)));

    private static readonly Dictionary<string, double> Env = new() { ["x"] = 3, ["y"] = -7 };

    /// <summary>A random tree as an s-expression, as text with as few parentheses as possible, and its value.</summary>
    private sealed record Sample(string Tree, string Text, int Level, double Value)
    {
        private const int Sum = 1, Product = 2, Unary = 3, Power = 4, Atom = 5;

        private string In(int least) => Level < least ? $"({Text})" : Text;

        public static Sample Create(Random random, int depth)
        {
            var kind = random.Next(depth == 0 ? 2 : 10);
            if (kind == 0)
            {
                var n = random.Next(21);
                return new Sample($"{n}", $"{n}", Atom, n);
            }
            if (kind == 1)
            {
                var name = random.Next(2) == 0 ? "x" : "y";
                return new Sample(name, name, Atom, Env[name]);
            }
            var a = Create(random, depth - 1);
            if (kind == 2)
            {
                return new Sample($"(neg {a.Tree})", $"-{a.In(Unary)}", Unary, -a.Value);
            }
            if (kind == 3)
            {
                var n = random.Next(4);
                return new Sample($"(^ {a.Tree} {n})", $"{a.In(Atom)}^{n}", Power, Math.Pow(a.Value, n));
            }
            var b = Create(random, depth - 1);
            return kind switch
            {
                4 => new Sample($"(call max {a.Tree} {b.Tree})", $"max({a.Text}, {b.Text})", Atom, Math.Max(a.Value, b.Value)),
                5 or 6 => new Sample($"(+ {a.Tree} {b.Tree})", $"{a.In(Sum)} + {b.In(Product)}", Sum, a.Value + b.Value),
                7 or 8 => new Sample($"(- {a.Tree} {b.Tree})", $"{a.In(Sum)} - {b.In(Product)}", Sum, a.Value - b.Value),
                _ => new Sample($"(* {a.Tree} {b.Tree})", $"{a.In(Product)}*{b.In(Unary)}", Product, a.Value * b.Value),
            };
        }
    }

    [Fact]
    public void Random_trees_survive_printing_and_parsing()
    {
        var random = new Random(2026);
        for (var round = 0; round < 1500; round++)
        {
            var sample = Sample.Create(random, 5);
            var parsed = Expr.Parse(sample.Text);
            Assert.Equal(sample.Tree, Expr.ToSexpr(parsed));
            Assert.Equal(sample.Value, Expr.Evaluate(parsed, Env));
        }
    }
}
