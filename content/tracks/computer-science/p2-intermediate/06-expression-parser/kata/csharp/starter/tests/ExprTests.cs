using Xunit;

namespace Dojo.Tests;

public class ExprTests
{
    [Fact]
    public void Tokens_of_a_small_expression() =>
        Assert.Equal<Token>(
            [new(TokenKind.Ident, "x", 0), new(TokenKind.Op, "*", 1), new(TokenKind.Number, "2", 2), new(TokenKind.Eof, "", 3)],
            Expr.Tokenize("x*2"));

    [Fact]
    public void Precedence_shows_in_the_tree() =>
        Assert.Equal("(+ 1 (* 2 x))", Expr.ToSexpr(Expr.Parse("1 + 2 * x")));

    [Fact]
    public void Evaluate_with_a_variable() =>
        Assert.Equal(21, Expr.Evaluate(Expr.Parse("1 + 2 * x"), new Dictionary<string, double> { ["x"] = 10 }));
}
