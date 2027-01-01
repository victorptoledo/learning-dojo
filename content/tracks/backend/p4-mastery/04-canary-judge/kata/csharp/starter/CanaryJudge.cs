namespace Dojo;

/// <summary>Compares a canary with the baseline that ran at the same time.</summary>
public static class CanaryJudge
{
    /// <summary>The 99th percentile by nearest rank, or 0 without values.</summary>
    public static long P99(IReadOnlyList<long> latenciesMs)
    {
        throw new NotImplementedException("todo sort a copy and take the nearest rank");
    }

    /// <summary>Whether the canary should go further, and why not.</summary>
    public static Verdict Judge(Window baseline, Window canary, Thresholds thresholds)
    {
        throw new NotImplementedException("todo follow the five rules in the README, in order");
    }
}
