using System.Globalization;

namespace Dojo;

/// <summary>A lexer, a recursive-descent parser and a tree-walking evaluator for arithmetic expressions.</summary>
public static class Expr
{
    /// <summary>The tokens of the source, ending with an Eof token.</summary>
    public static IReadOnlyList<Token> Tokenize(string source)
    {
        var tokens = new List<Token>();
        var pos = 0;
        while (pos < source.Length)
        {
            var start = pos;
            var c = source[pos];
            if (char.IsWhiteSpace(c))
            {
                pos++;
                continue;
            }
            TokenKind kind;
            if (char.IsAsciiDigit(c))
            {
                kind = TokenKind.Number;
                Skip(char.IsAsciiDigit);
                if (pos + 1 < source.Length && source[pos] == '.' && char.IsAsciiDigit(source[pos + 1]))
                {
                    pos++;
                    Skip(char.IsAsciiDigit);
                }
            }
            else if (char.IsAsciiLetter(c) || c == '_')
            {
                kind = TokenKind.Ident;
                Skip(next => char.IsAsciiLetterOrDigit(next) || next == '_');
            }
            else if ("+-*/%^(),".Contains(c))
            {
                kind = TokenKind.Op;
                pos++;
            }
            else
            {
                throw new ParseException($"unexpected character '{c}'", pos);
            }
            tokens.Add(new Token(kind, source[start..pos], start));
        }
        tokens.Add(new Token(TokenKind.Eof, "", source.Length));
        return tokens;

        void Skip(Predicate<char> wanted)
        {
            while (pos < source.Length && wanted(source[pos]))
            {
                pos++;
            }
        }
    }

    /// <summary>The tree of a whole expression.</summary>
    public static Node Parse(string source)
    {
        var parser = new Parser(Tokenize(source));
        var node = parser.Sum();
        return parser.Current.Kind == TokenKind.Eof ? node : throw parser.Unexpected("the end of the expression");
    }

    /// <summary>The tree as nested parentheses: (+ 1 (* 2 x)), (neg x), (call max a b).</summary>
    public static string ToSexpr(Node node)
    {
        return node switch
        {
            Num(var value) => value.ToString(CultureInfo.InvariantCulture),
            Var(var name) => name,
            Neg(var operand) => $"(neg {ToSexpr(operand)})",
            Binary(var op, var left, var right) => $"({op} {ToSexpr(left)} {ToSexpr(right)})",
            Call(var name, var args) => $"(call {string.Join(' ', args.Select(ToSexpr).Prepend(name))})",
            _ => throw new ArgumentException($"not a node: {node}", nameof(node)),
        };
    }

    /// <summary>The value of a tree, with variables from env and the functions of Builtins.</summary>
    public static double Evaluate(Node node, IReadOnlyDictionary<string, double>? env = null)
    {
        return node switch
        {
            Num(var value) => value,
            Var(var name) when env is not null && env.TryGetValue(name, out var value) => value,
            Var(var name) => throw new EvalException($"unknown variable {name}"),
            Neg(var operand) => -Evaluate(operand, env),
            Binary(var op, var left, var right) => Operate(op, Evaluate(left, env), Evaluate(right, env)),
            Call(var name, var args) => Invoke(name, [.. args.Select(arg => Evaluate(arg, env))]),
            _ => throw new ArgumentException($"not a node: {node}", nameof(node)),
        };
    }

    private static double Operate(char op, double a, double b) => (op, a, b) switch
    {
        ('/' or '%', _, 0) or ('^', 0, < 0) => throw new EvalException("division by zero"),
        ('+', _, _) => a + b,
        ('-', _, _) => a - b,
        ('*', _, _) => a * b,
        ('/', _, _) => a / b,
        ('%', _, _) => a % b,
        ('^', _, _) => Math.Pow(a, b),
        _ => throw new EvalException($"unknown operator {op}"),
    };

    private static double Invoke(string name, double[] args)
    {
        if (!Builtins.All.TryGetValue(name, out var builtin))
        {
            throw new EvalException($"unknown function {name}");
        }
        if (args.Length < builtin.MinArgs || args.Length > builtin.MaxArgs)
        {
            throw new EvalException($"wrong number of arguments for {name}");
        }
        if (name == "sqrt" && args[0] < 0)
        {
            throw new EvalException("the square root of a negative number");
        }
        return builtin.Apply(args);
    }

    private sealed class Parser(IReadOnlyList<Token> tokens)
    {
        private int next;

        public Token Current => tokens[next];

        public Node Sum()
        {
            var node = Product();
            while (At("+-"))
            {
                node = new Binary(Advance().Text[0], node, Product());
            }
            return node;
        }

        public ParseException Unexpected(string wanted)
        {
            var found = Current.Kind == TokenKind.Eof ? "the end" : $"'{Current.Text}'";
            return new ParseException($"expected {wanted} but found {found}", Current.Pos);
        }

        private Token Advance() => tokens[next++];

        private bool At(string operators) => Current.Kind == TokenKind.Op && operators.Contains(Current.Text);

        private void Expect(string text)
        {
            if (!At(text))
            {
                throw Unexpected($"'{text}'");
            }
            next++;
        }

        private Node Product()
        {
            var node = Unary();
            while (At("*/%"))
            {
                node = new Binary(Advance().Text[0], node, Unary());
            }
            return node;
        }

        private Node Unary()
        {
            if (!At("-"))
            {
                return Power();
            }
            next++;
            return new Neg(Unary());
        }

        private Node Power()
        {
            var left = Atom();
            return At("^") ? new Binary(Advance().Text[0], left, Unary()) : left;
        }

        private Node Atom()
        {
            if (At("("))
            {
                next++;
                var node = Sum();   // the rule expr
                Expect(")");
                return node;
            }
            switch (Current.Kind)
            {
                case TokenKind.Number:
                    return new Num(double.Parse(Advance().Text, CultureInfo.InvariantCulture));
                case TokenKind.Ident:
                    var name = Advance().Text;
                    return At("(") ? new Call(name, Arguments()) : new Var(name);
                default:
                    throw Unexpected("a number, a name or '('");
            }
        }

        private List<Node> Arguments()
        {
            var args = new List<Node>();
            Expect("(");
            if (!At(")"))
            {
                args.Add(Sum());
                while (At(","))
                {
                    next++;
                    args.Add(Sum());
                }
            }
            Expect(")");
            return args;
        }
    }
}
