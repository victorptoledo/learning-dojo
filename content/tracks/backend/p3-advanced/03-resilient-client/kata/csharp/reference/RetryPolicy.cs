namespace Dojo;

/// <summary>How often to try, and how long to wait: the waits grow by Multiplier, up to MaxDelay.</summary>
public sealed record RetryPolicy(int MaxAttempts, TimeSpan InitialDelay, double Multiplier, TimeSpan MaxDelay)
{
    /// <summary>The wait before this attempt (2 is the first retry).</summary>
    public TimeSpan DelayBefore(int attempt) =>
        attempt < 2
            ? TimeSpan.Zero
            : TimeSpan.FromTicks((long)Math.Min(InitialDelay.Ticks * Math.Pow(Multiplier, attempt - 2), MaxDelay.Ticks));
}
