namespace Dojo;

/// <summary>One token bucket per client: an API key, a user id or an IP address.</summary>
public sealed class RateLimiter
{
    private readonly TimeProvider clock;

    public RateLimiter(long capacity, long refillTokens, TimeSpan refillPeriod, TimeProvider clock)
    {
        // TODO: remember what a new bucket needs.
        this.clock = clock;
    }

    public Decision Check(string client) =>
        throw new NotImplementedException("todo decide with the bucket of the client");
}
