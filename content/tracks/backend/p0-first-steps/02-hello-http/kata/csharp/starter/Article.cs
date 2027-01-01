namespace Dojo;

/// <summary>An article; the version grows by one on every change.</summary>
public sealed record Article(long Id, string Title, string Body, int Version);

/// <summary>What a client sends to change an article.</summary>
public sealed record ArticleUpdate(string Title, string Body);
