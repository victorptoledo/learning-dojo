namespace Dojo;

/// <summary>A lexer, a recursive-descent parser and a tree-walking evaluator for arithmetic expressions.</summary>
public static class Expr
{
    /// <summary>The tokens of the source, ending with an Eof token.</summary>
    public static IReadOnlyList<Token> Tokenize(string source)
    {
        throw new NotImplementedException("todo write Tokenize()");
    }

    /// <summary>The tree of a whole expression.</summary>
    public static Node Parse(string source)
    {
        throw new NotImplementedException("todo write Parse()");
    }

    /// <summary>The tree as nested parentheses: (+ 1 (* 2 x)), (neg x), (call max a b).</summary>
    public static string ToSexpr(Node node)
    {
        throw new NotImplementedException("todo write ToSexpr()");
    }

    /// <summary>The value of a tree, with variables from env and the functions of Builtins.</summary>
    public static double Evaluate(Node node, IReadOnlyDictionary<string, double>? env = null)
    {
        throw new NotImplementedException("todo write Evaluate()");
    }
}
