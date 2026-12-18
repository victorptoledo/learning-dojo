using System.Globalization;
using System.Text.RegularExpressions;

namespace Dojo;

/// <summary>A recursive-descent parser that turns formula text into an expression tree.</summary>
public sealed partial class Formula
{
    private readonly string text;
    private int pos;

    private Formula(string text) => this.text = text;

    public static IExpr Parse(string text)
    {
        var parser = new Formula(text);
        var expr = parser.Expr();
        parser.Skip();
        if (parser.pos != text.Length)
        {
            throw parser.Error();
        }
        return expr;
    }

    private IExpr Expr()
    {
        var left = Term();
        while (Peek() is '+' or '-')
        {
            var op = text[pos++];
            left = new Binary(op, left, Term());
        }
        return left;
    }

    private IExpr Term()
    {
        var left = Factor();
        while (Peek() is '*' or '/')
        {
            var op = text[pos++];
            left = new Binary(op, left, Factor());
        }
        return left;
    }

    private IExpr Factor()
    {
        var c = Peek();
        if (c == '(')
        {
            pos++;
            var inner = Expr();
            Expect(')');
            return inner;
        }
        if (char.IsAsciiDigit(c))
        {
            var number = NumberPattern().Match(text, pos).Value;
            pos += number.Length;
            if (pos < text.Length && text[pos] == '.')
            {
                throw Error();
            }
            return new Num(double.Parse(number, CultureInfo.InvariantCulture));
        }
        if (string.CompareOrdinal(text, pos, "SUM(", 0, 4) == 0)
        {
            pos += 4;
            var first = Reference();
            Expect(':');
            var last = Reference();
            Expect(')');
            return new Sum(CellRange.Parse($"{first}:{last}"));
        }
        return new Ref(Reference());
    }

    private string Reference()
    {
        Skip();
        var end = pos;
        while (end < text.Length && char.IsAsciiLetterOrDigit(text[end]))
        {
            end++;
        }
        var name = text[pos..end];
        if (!RefPattern().IsMatch(name))
        {
            throw Error();
        }
        pos = end;
        return name;
    }

    private void Expect(char c)
    {
        if (Peek() != c)
        {
            throw Error();
        }
        pos++;
    }

    private char Peek()
    {
        Skip();
        return pos < text.Length ? text[pos] : '\0';
    }

    private void Skip()
    {
        while (pos < text.Length && text[pos] == ' ')
        {
            pos++;
        }
    }

    private ArgumentException Error() => new($"cannot read the formula {text} at position {pos}");

    [GeneratedRegex(@"\G[0-9]+(\.[0-9]+)?")]
    private static partial Regex NumberPattern();

    [GeneratedRegex("^[A-Z][1-9][0-9]?$")]
    private static partial Regex RefPattern();
}
