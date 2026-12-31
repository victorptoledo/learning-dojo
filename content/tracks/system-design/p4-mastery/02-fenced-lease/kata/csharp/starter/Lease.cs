namespace Dojo;

/// <summary>A lease: the owner may act until it expires, and stamps its writes with the token.</summary>
public sealed record Lease(string Owner, long Token, DateTimeOffset ExpiresAt);

/// <summary>Thrown by the store when a write carries a token older than one it has already seen.</summary>
public class StaleTokenException(long token, long highest) : Exception($"token {token} is older than {highest}");
