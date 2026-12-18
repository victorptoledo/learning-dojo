using Xunit;

namespace Dojo.Tests;

public class SheetTests
{
    [Fact]
    public void Formulas_follow_precedence()
    {
        Assert.Equal(7, Formula.Parse("1+2*3").Eval(_ => 0));
        Assert.Equal(9, Formula.Parse("(1+2)*3").Eval(_ => 0));
    }

    [Fact]
    public void Ranges_walk_row_by_row() => Assert.Equal(["A1", "B1", "A2", "B2"], CellRange.Parse("A1:B2"));

    [Fact]
    public void Formulas_follow_their_inputs()
    {
        var sheet = new Sheet();
        sheet.Set("A1", "2");
        sheet.Set("B1", "=A1*3");
        sheet.Set("A1", "5");
        Assert.Equal(15, sheet.Value("B1"));
    }
}
