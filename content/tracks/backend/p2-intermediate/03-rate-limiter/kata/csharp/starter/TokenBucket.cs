namespace Dojo;

/// <summary>A token bucket: starts full and refills continuously. Safe to use from many threads.</summary>
public sealed class TokenBucket
{
    private readonly TimeProvider clock;

    public TokenBucket(long capacity, long refillTokens, TimeSpan refillPeriod, TimeProvider clock)
    {
        // TODO: check the arguments and start full.
        this.clock = clock;
    }

    /// <summary>Takes the tokens if they are all there; otherwise takes nothing.</summary>
    public bool TryAcquire(long tokens = 1) =>
        throw new NotImplementedException("todo refill, then take all of the tokens or none");

    /// <summary>Whole tokens now.</summary>
    public long Available() => throw new NotImplementedException("todo refill, then count the whole tokens");

    /// <summary>How long until one token is available: zero if one already is.</summary>
    public TimeSpan RetryAfter() => throw new NotImplementedException("todo refill, then work out the wait");
}
