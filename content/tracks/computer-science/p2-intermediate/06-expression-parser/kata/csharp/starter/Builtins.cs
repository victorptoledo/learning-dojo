namespace Dojo;

/// <summary>A function of MinArgs to MaxArgs numbers.</summary>
public sealed record Builtin(int MinArgs, int MaxArgs, Func<double[], double> Apply);

/// <summary>The functions an expression can call.</summary>
public static class Builtins
{
    public static readonly IReadOnlyDictionary<string, Builtin> All = new Dictionary<string, Builtin>
    {
        ["abs"] = new(1, 1, args => Math.Abs(args[0])),
        ["sqrt"] = new(1, 1, args => Math.Sqrt(args[0])),
        ["min"] = new(1, int.MaxValue, args => args.Min()),
        ["max"] = new(1, int.MaxValue, args => args.Max()),
    };
}
