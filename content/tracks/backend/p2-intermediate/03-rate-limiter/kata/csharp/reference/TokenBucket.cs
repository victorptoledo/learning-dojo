namespace Dojo;

/// <summary>A token bucket: starts full and refills continuously. Safe to use from many threads.</summary>
/// <remarks>
/// Tokens are counted in ticks of refill, so the arithmetic is exact: one token is worth as many
/// units as the period has ticks, and every elapsed tick adds as many units as the refill has tokens.
/// </remarks>
public sealed class TokenBucket
{
    private readonly Lock gate = new();
    private readonly TimeProvider clock;
    private readonly long refill;
    private readonly long period;
    private readonly long full;
    private long units;
    private long last;

    public TokenBucket(long capacity, long refillTokens, TimeSpan refillPeriod, TimeProvider clock)
    {
        ArgumentOutOfRangeException.ThrowIfNegativeOrZero(capacity);
        ArgumentOutOfRangeException.ThrowIfNegativeOrZero(refillTokens);
        ArgumentOutOfRangeException.ThrowIfLessThanOrEqual(refillPeriod, TimeSpan.Zero);
        this.clock = clock;
        refill = refillTokens;
        period = refillPeriod.Ticks;
        full = checked(capacity * period);
        units = full;
        last = clock.GetTimestamp();
    }

    /// <summary>Takes the tokens if they are all there; otherwise takes nothing.</summary>
    public bool TryAcquire(long tokens = 1)
    {
        lock (gate)
        {
            var needed = checked(tokens * period);
            if (Refilled() < needed)
            {
                return false;
            }

            units -= needed;
            return true;
        }
    }

    /// <summary>Whole tokens now.</summary>
    public long Available()
    {
        lock (gate)
        {
            return Refilled() / period;
        }
    }

    /// <summary>How long until one token is available: zero if one already is.</summary>
    public TimeSpan RetryAfter()
    {
        lock (gate)
        {
            var missing = Math.Max(0, period - Refilled());
            return TimeSpan.FromTicks((missing + refill - 1) / refill);
        }
    }

    /// <summary>The units now. Needs the lock.</summary>
    private long Refilled()
    {
        var now = clock.GetTimestamp();
        var elapsed = clock.GetElapsedTime(last, now).Ticks;
        units = elapsed > (full - units) / refill ? full : units + (elapsed * refill);
        last = now;
        return units;
    }
}
