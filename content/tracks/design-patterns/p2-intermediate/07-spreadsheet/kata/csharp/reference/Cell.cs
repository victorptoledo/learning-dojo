namespace Dojo;

/// <summary>One cell: what was typed, its parsed formula and its value. It knows no other cell.</summary>
internal sealed class Cell(string input, IExpr formula)
{
    public string Input { get; } = input;

    public IExpr Formula { get; } = formula;

    public double Value { get; set; }
}
