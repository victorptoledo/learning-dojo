namespace Dojo;

/// <summary>How often to try, and how long to wait: the waits grow by Multiplier, up to MaxDelay.</summary>
public sealed record RetryPolicy(int MaxAttempts, TimeSpan InitialDelay, double Multiplier, TimeSpan MaxDelay)
{
    /// <summary>The wait before this attempt (2 is the first retry).</summary>
    public TimeSpan DelayBefore(int attempt) =>
        throw new NotImplementedException("todo compute the delay, capped at MaxDelay");
}
