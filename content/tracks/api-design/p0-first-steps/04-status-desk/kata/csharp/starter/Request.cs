namespace Dojo;

/// <summary>
/// A request to the articles API. Token is the bearer token, Body the article's title for Post,
/// Put and Patch, and IfMatch the If-Match header; each is null when there is none.
/// </summary>
public sealed record Request(
    Method Method, string Path, string? Token = null, string? Body = null, string? IfMatch = null);
