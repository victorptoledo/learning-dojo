namespace Dojo;

/// <summary>One token bucket per client: an API key, a user id or an IP address.</summary>
public sealed class RateLimiter(long capacity, long refillTokens, TimeSpan refillPeriod, TimeProvider clock)
{
    private readonly Lock gate = new();
    private readonly Dictionary<string, TokenBucket> buckets = [];

    public Decision Check(string client)
    {
        lock (gate)
        {
            if (!buckets.TryGetValue(client, out var bucket))
            {
                bucket = new TokenBucket(capacity, refillTokens, refillPeriod, clock);
                buckets.Add(client, bucket);
            }

            var allowed = bucket.TryAcquire();
            return new Decision(allowed, bucket.Available(), allowed ? TimeSpan.Zero : bucket.RetryAfter());
        }
    }
}
