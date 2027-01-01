namespace Dojo.Fitness;

/// <summary>Lets known violations stay, and fails on new ones.</summary>
public static class Ratchet
{
    public static RatchetResult Check(IReadOnlySet<string> baseline, IReadOnlySet<string> current)
    {
        throw new NotImplementedException("todo compare the baseline with the current violations");
    }
}
