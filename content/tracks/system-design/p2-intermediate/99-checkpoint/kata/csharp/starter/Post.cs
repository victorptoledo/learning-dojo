namespace Dojo;

/// <summary>A post: ids grow with every post, <c>At</c> comes from the service's clock.</summary>
public sealed record Post(long Id, string Author, DateTimeOffset At);
