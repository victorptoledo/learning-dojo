using System.Globalization;

namespace Dojo;

/// <summary>Compares a canary with the baseline that ran at the same time.</summary>
public static class CanaryJudge
{
    /// <summary>The 99th percentile by nearest rank, or 0 without values.</summary>
    public static long P99(IReadOnlyList<long> latenciesMs)
    {
        var rank = ((latenciesMs.Count * 99L) + 99) / 100;
        return latenciesMs.Order().ElementAtOrDefault((int)rank - 1);
    }

    /// <summary>Whether the canary should go further, and why not.</summary>
    public static Verdict Judge(Window baseline, Window canary, Thresholds thresholds)
    {
        foreach (var side in (Window[])[baseline, canary])
        {
            if (side.Errors < 0 || side.Errors > side.Requests)
            {
                throw new ArgumentException("errors must be between 0 and the requests");
            }
        }

        if (Math.Min(baseline.Requests, canary.Requests) < thresholds.MinRequests)
        {
            return new Verdict(Decision.Hold, ["not enough traffic"]);
        }

        List<string> reasons = [];
        var errorsBefore = (double)baseline.Errors / baseline.Requests;
        var errorsNow = (double)canary.Errors / canary.Requests;
        if (errorsNow - errorsBefore > thresholds.MaxErrorRateIncrease)
        {
            reasons.Add(string.Create(
                CultureInfo.InvariantCulture, $"error rate {errorsNow * 100:F2}% vs {errorsBefore * 100:F2}%"));
        }

        var p99Before = P99(baseline.LatenciesMs);
        var p99Now = P99(canary.LatenciesMs);
        if (p99Now > p99Before * (1 + thresholds.MaxLatencyIncrease))
        {
            reasons.Add($"p99 latency {p99Now} ms vs {p99Before} ms");
        }

        // ... the same for the p99 latency
        return new Verdict(reasons.Count > 0 ? Decision.Rollback : Decision.Promote, reasons);
    }
}
