namespace Dojo;

/// <summary>A short link: /code redirects to the url.</summary>
public sealed record Link(string Code, string Url, long Clicks);

/// <summary>POST /links: the target url, and an optional custom code.</summary>
public sealed record NewLink(string? Url, string? Code);
