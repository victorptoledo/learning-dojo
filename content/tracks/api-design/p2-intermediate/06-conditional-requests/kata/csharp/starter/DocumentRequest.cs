namespace Dojo;

/// <summary>The new content of a document. A field that is not in the JSON is null.</summary>
public sealed record DocumentRequest(string? Title, string? Body)
{
    /// <summary>The values, or a BadHttpRequestException (400).</summary>
    public (string Title, string Body) Validated() =>
        string.IsNullOrWhiteSpace(Title) || Body is null
            ? throw new BadHttpRequestException("send a title that is not blank, and a body")
            : (Title, Body);
}
