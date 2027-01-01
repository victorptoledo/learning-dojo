namespace Dojo;

/// <summary>The answer for one request: allowed or not, what is left, and when to retry (zero when allowed).</summary>
public sealed record Decision(bool Allowed, long Remaining, TimeSpan RetryAfter);
