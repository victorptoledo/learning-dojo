using System.Text.RegularExpressions;

namespace Dojo;

/// <summary>Compiles a small imperative language to stack-machine bytecode.</summary>
public static class Compiler
{
    public static IReadOnlyList<Instr> Compile(string source)
    {
        var parser = new Parser(Tokenize(source));
        parser.Statements(parser.AtEnd);
        return parser.Code;
    }

    private enum Kind { Number, Name, Symbol, Newline, End }

    /// <summary>A piece of the source; a keyword is a symbol too.</summary>
    private readonly record struct Token(Kind Kind, string Text, int Line);

    private static readonly HashSet<string> Keywords = ["let", "print", "while", "if", "else"];

    private static readonly Dictionary<string, Op> Sums = new() { ["+"] = Op.Add, ["-"] = Op.Sub };

    private static readonly Dictionary<string, Op> Products = new() { ["*"] = Op.Mul, ["/"] = Op.Div, ["%"] = Op.Mod };

    private static readonly Dictionary<string, Op> Comparisons = new()
    {
        ["<"] = Op.Lt, ["<="] = Op.Le, [">"] = Op.Gt, [">="] = Op.Ge, ["=="] = Op.Eq, ["!="] = Op.Ne,
    };

    private static readonly Regex TokenPattern = new(
        @"\G(?:[ \t\r]+|\#[^\n]*|(?<Newline>\n)|(?<Number>[0-9]+)|(?<Name>[A-Za-z_][A-Za-z0-9_]*)|(?<Symbol>[<>=!]=|[-+*/%<>=(){};]))");

    private static List<Token> Tokenize(string source)
    {
        var tokens = new List<Token>();
        var line = 1;
        for (var pos = 0; pos < source.Length;)
        {
            var match = TokenPattern.Match(source, pos);
            if (!match.Success)
            {
                throw new CompileException($"unexpected character '{source[pos]}'", line);
            }
            var text = match.Value;
            if (match.Groups["Number"].Success)
            {
                if (!long.TryParse(text, out _))
                {
                    throw new CompileException($"number too large: {text}", line);
                }
                tokens.Add(new Token(Kind.Number, text, line));
            }
            else if (match.Groups["Name"].Success)
            {
                tokens.Add(new Token(Keywords.Contains(text) ? Kind.Symbol : Kind.Name, text, line));
            }
            else if (match.Groups["Symbol"].Success)
            {
                tokens.Add(new Token(Kind.Symbol, text, line));
            }
            else if (match.Groups["Newline"].Success)
            {
                tokens.Add(new Token(Kind.Newline, text, line++));
            }
            pos += match.Length;
        }
        tokens.Add(new Token(Kind.End, "", line));
        return tokens;
    }

    /// <summary>A recursive-descent parser that emits code while it recognises each rule.</summary>
    private sealed class Parser(List<Token> tokens)
    {
        private readonly Dictionary<string, int> slots = [];
        private int next;

        public List<Instr> Code { get; } = [];

        private Token Current => tokens[next];

        public bool AtEnd() => Current.Kind == Kind.End;

        public void Statements(Func<bool> done)
        {
            SkipSeparators();
            while (!done())
            {
                Statement();
                if (!(AtSeparator() || At("}") || AtEnd()))
                {
                    throw Unexpected("the end of the statement");
                }
                SkipSeparators();
            }
        }

        private bool At(string text) => Current.Kind == Kind.Symbol && Current.Text == text;

        private bool AtSeparator() => Current.Kind == Kind.Newline || At(";");

        /// <summary>Takes the next token if it is this symbol or keyword.</summary>
        private bool Accept(string text)
        {
            var found = At(text);
            next += found ? 1 : 0;
            return found;
        }

        private bool AcceptOperator(Dictionary<string, Op> operators, out Op op)
        {
            op = default;
            var found = Current.Kind == Kind.Symbol && operators.TryGetValue(Current.Text, out op);
            next += found ? 1 : 0;
            return found;
        }

        private void Expect(string text)
        {
            if (!Accept(text))
            {
                throw Unexpected($"'{text}'");
            }
        }

        private Token Name()
        {
            return Current.Kind == Kind.Name ? tokens[next++] : throw Unexpected("a variable name");
        }

        private CompileException Unexpected(string wanted)
        {
            var found = Current.Kind switch
            {
                Kind.End => "the end of the input",
                Kind.Newline => "the end of the line",
                _ => $"'{Current.Text}'",
            };
            return new CompileException($"expected {wanted} but found {found}", Current.Line);
        }

        private void SkipSeparators()
        {
            while (AtSeparator())
            {
                next++;
            }
        }

        private int SlotOf(Token name) => slots.TryGetValue(name.Text, out var slot)
            ? slot
            : throw new CompileException($"undefined variable '{name.Text}'", name.Line);

        /// <summary>Appends an instruction and returns its index.</summary>
        private int Emit(Op op, long arg = 0)
        {
            Code.Add(new Instr(op, arg));
            return Code.Count - 1;
        }

        /// <summary>Makes the jump at an index land on the next instruction to be emitted.</summary>
        private void Patch(int index) => Code[index] = Code[index] with { Arg = Code.Count };

        private void Block()
        {
            Expect("{");
            Statements(() => At("}") || AtEnd());
            Expect("}");
        }

        private void Statement()
        {
            if (Accept("let"))
            {
                Let();
            }
            else if (Accept("print"))
            {
                Expression();
                Emit(Op.Print);
            }
            else if (Accept("while"))
            {
                While();
            }
            else if (Accept("if"))
            {
                If();
            }
            else if (Current.Kind == Kind.Name)
            {
                var name = Name();
                Expect("=");
                Expression();
                Emit(Op.Store, SlotOf(name));
            }
            else
            {
                throw Unexpected("a statement");
            }
        }

        // the methods run after the keyword was taken
        private void Let()
        {
            var name = Name();
            if (slots.ContainsKey(name.Text))
            {
                throw new CompileException($"'{name.Text}' is already declared", name.Line);
            }
            Expect("=");
            Expression();   // before the declaration: `let x = x` is an error
            slots[name.Text] = slots.Count;
            Emit(Op.Store, slots[name.Text]);
        }

        private void While()
        {
            var start = Code.Count;
            Expression();
            var exit = Emit(Op.JumpIfZero);   // Emit returns the index of the instruction
            Block();
            Emit(Op.Jump, start);
            Patch(exit);                      // the target is the current Code.Count
        }

        private void If()
        {
            Expression();
            var skip = Emit(Op.JumpIfZero);
            Block();
            if (!Accept("else"))
            {
                Patch(skip);
                return;
            }
            var end = Emit(Op.Jump);
            Patch(skip);
            if (Accept("if"))
            {
                If();
            }
            else
            {
                Block();
            }
            Patch(end);
        }

        private void Expression()
        {
            Sum();
            if (!AcceptOperator(Comparisons, out var comparison))
            {
                return;
            }
            Sum();
            Emit(comparison);
            var line = Current.Line;
            if (AcceptOperator(Comparisons, out _))
            {
                throw new CompileException("comparisons cannot be chained", line);
            }
        }

        private void Sum()
        {
            Product();
            while (AcceptOperator(Sums, out var op))
            {
                Product();
                Emit(op);
            }
        }

        private void Product()
        {
            Unary();
            while (AcceptOperator(Products, out var op))
            {
                Unary();
                Emit(op);
            }
        }

        private void Unary()
        {
            if (Accept("-"))
            {
                Unary();
                Emit(Op.Neg);
            }
            else
            {
                Atom();
            }
        }

        private void Atom()
        {
            if (Accept("("))
            {
                Expression();
                Expect(")");
            }
            else if (Current.Kind == Kind.Number)
            {
                Emit(Op.Push, long.Parse(tokens[next++].Text));
            }
            else if (Current.Kind == Kind.Name)
            {
                Emit(Op.Load, SlotOf(Name()));
            }
            else
            {
                throw Unexpected("a number, a variable or '('");
            }
        }
    }
}
