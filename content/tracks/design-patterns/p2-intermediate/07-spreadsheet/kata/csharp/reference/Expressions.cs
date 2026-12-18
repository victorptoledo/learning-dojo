namespace Dojo;

/// <summary>A parsed formula: each kind of expression is its own class (Interpreter).</summary>
public interface IExpr
{
    double Eval(Func<string, double> cells);

    IReadOnlySet<string> Refs();
}

internal sealed record Num(double Value) : IExpr
{
    public double Eval(Func<string, double> cells) => Value;

    public IReadOnlySet<string> Refs() => new HashSet<string>();
}

internal sealed record Ref(string Name) : IExpr
{
    public double Eval(Func<string, double> cells) => cells(Name);

    public IReadOnlySet<string> Refs() => new HashSet<string> { Name };
}

internal sealed record Binary(char Op, IExpr Left, IExpr Right) : IExpr
{
    public double Eval(Func<string, double> cells)
    {
        double a = Left.Eval(cells), b = Right.Eval(cells);
        return Op switch
        {
            '+' => a + b,
            '-' => a - b,
            '*' => a * b,
            _ => a / b,
        };
    }

    public IReadOnlySet<string> Refs()
    {
        var all = new HashSet<string>(Left.Refs());
        all.UnionWith(Right.Refs());
        return all;
    }
}

internal sealed record Sum(CellRange Range) : IExpr
{
    public double Eval(Func<string, double> cells) => Range.Sum(cells);

    public IReadOnlySet<string> Refs() => new HashSet<string>(Range);
}
