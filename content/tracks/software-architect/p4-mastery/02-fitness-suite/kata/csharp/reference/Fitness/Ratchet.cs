namespace Dojo.Fitness;

/// <summary>Lets known violations stay, and fails on new ones.</summary>
public static class Ratchet
{
    public static RatchetResult Check(IReadOnlySet<string> baseline, IReadOnlySet<string> current)
    {
        return new RatchetResult(
            [.. current.Except(baseline).Order(StringComparer.Ordinal)],
            [.. baseline.Except(current).Order(StringComparer.Ordinal)]);
    }
}
