namespace Dojo;

/// <summary>A message on the bus: either the payload itself (inline) or a claim on the blob store.</summary>
public sealed record Envelope(byte[]? Inline, string? Claim);
