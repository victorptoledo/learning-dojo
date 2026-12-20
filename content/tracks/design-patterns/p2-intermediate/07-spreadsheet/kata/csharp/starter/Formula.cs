namespace Dojo;

/// <summary>A parsed formula. todo: one class per kind of expression (number, reference, operation, SUM).</summary>
public interface IExpr
{
    double Eval(Func<string, double> cells);

    IReadOnlySet<string> Refs();
}

public static class Formula
{
    /// <summary>todo: numbers, cell references, + - * /, parentheses and SUM(A1:B2), without the '='.</summary>
    public static IExpr Parse(string text) => throw new NotImplementedException();
}
