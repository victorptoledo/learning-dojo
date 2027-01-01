namespace Dojo;

/// <summary>A document. The version goes up by one on every change; UpdatedAt has whole seconds.</summary>
public sealed record Document(string Id, string Title, string Body, long Version, DateTimeOffset UpdatedAt);
