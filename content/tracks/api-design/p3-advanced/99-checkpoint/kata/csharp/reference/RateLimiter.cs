namespace Dojo;

/// <summary>A token bucket per partner: 10 tokens, refilled continuously at one per second.</summary>
public sealed class RateLimiter(Ticker ticker)
{
    private const int Capacity = 10;
    private const long Full = Capacity * 1000;

    private readonly Lock gate = new();
    private readonly Dictionary<string, (long Left, DateTimeOffset At)> buckets = [];

    public static string Policy => $"\"default\";q={Capacity};w={Capacity}";

    public Decision Take(string partnerId)
    {
        lock (gate)
        {
            var (left, at) = buckets.GetValueOrDefault(partnerId, (Full, ticker.Now));
            left = Math.Min(Full, left + (long)(ticker.Now - at).TotalMilliseconds);
            var allowed = left >= 1000;
            left -= allowed ? 1000 : 0;
            buckets[partnerId] = (left, ticker.Now);
            return new Decision(allowed, left);
        }
    }

    /// <summary>
    /// The outcome of one request. Tokens are counted in thousandths, so that time in milliseconds
    /// refills them exactly.
    /// </summary>
    public sealed record Decision(bool Allowed, long Left)
    {
        public string Header => $"\"default\";r={Left / 1000};t={CeilSeconds(Full - Left)}";

        public long RetryAfter => Math.Max(1, CeilSeconds(1000 - Left));

        private static long CeilSeconds(long thousandths) => (thousandths + 999) / 1000;
    }
}
