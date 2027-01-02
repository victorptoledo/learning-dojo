namespace Dojo;

public enum TokenKind { Number, Ident, Op, Eof }

/// <summary>A piece of the source: what it is, its text, and the position of its first character.</summary>
public readonly record struct Token(TokenKind Kind, string Text, int Pos);

/// <summary>A node of the syntax tree.</summary>
public abstract record Node;

public sealed record Num(double Value) : Node;

public sealed record Var(string Name) : Node;

public sealed record Neg(Node Operand) : Node;

public sealed record Binary(char Op, Node Left, Node Right) : Node;

public sealed record Call(string Name, IReadOnlyList<Node> Args) : Node;

/// <summary>The source is not an expression; <see cref="Pos"/> is where the problem was found.</summary>
public sealed class ParseException(string message, int pos) : Exception($"{message} at position {pos}")
{
    public int Pos { get; } = pos;
}

/// <summary>The expression is well formed, but it has no value.</summary>
public sealed class EvalException(string message) : Exception(message);
