namespace Dojo;

public enum Decision
{
    Promote,
    Hold,
    Rollback,
}

/// <summary>What one side of the comparison saw during the observation window.</summary>
public sealed record Window(long Requests, long Errors, IReadOnlyList<long> LatenciesMs);

/// <summary>What the canary must respect.</summary>
/// <param name="MinRequests">The traffic (at least 1) that each side needs before a decision means anything.</param>
/// <param name="MaxErrorRateIncrease">In absolute terms: 0.01 is one point.</param>
/// <param name="MaxLatencyIncrease">Of the p99, relative to the baseline: 0.2 is 20 %.</param>
public sealed record Thresholds(long MinRequests, double MaxErrorRateIncrease, double MaxLatencyIncrease);

public sealed record Verdict(Decision Decision, IReadOnlyList<string> Reasons);

public enum OrderStatus
{
    Open,
    Closed,
    Cancelled,
}

/// <summary>The order as the new checkout models it.</summary>
public sealed record Order(string Id, string Customer, OrderStatus Status, long TotalCents);

/// <summary>The legacy record could not be translated; the message names the field.</summary>
public sealed class LegacyDataException(string message) : Exception(message);
