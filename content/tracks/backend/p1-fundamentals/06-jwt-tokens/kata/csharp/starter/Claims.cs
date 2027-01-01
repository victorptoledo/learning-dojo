namespace Dojo;

/// <summary>What a token says: who (sub), until when (exp) and with which roles.</summary>
public sealed record Claims(string Subject, DateTimeOffset ExpiresAt, IReadOnlyList<string> Roles);
