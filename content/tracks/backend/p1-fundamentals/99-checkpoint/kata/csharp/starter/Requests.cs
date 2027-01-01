using System.Text.RegularExpressions;

namespace Dojo;

/// <summary>The body of POST /projects. A field that is not in the JSON is null.</summary>
public sealed record NewProject(string? Key, string? Name)
{
    /// <summary>The project, or a TrackerException (400).</summary>
    public Project Validated() =>
        Key is null || !Regex.IsMatch(Key, @"\A[A-Z]{2,10}\z")
            ? throw TrackerException.BadRequest("key must be 2 to 10 capital letters")
            : new Project(Key, Texts.Required("name", Name));
}

/// <summary>The body of POST /projects/{key}/issues.</summary>
public sealed record NewIssue(string? Title, string? Assignee)
{
    /// <summary>The title and the assignee (null when blank), or a TrackerException (400).</summary>
    public (string Title, string? Assignee) Validated() =>
        (Texts.Required("title", Title), Texts.Optional(Assignee));
}

public static class Texts
{
    public static string Required(string field, string? value) =>
        value?.Trim() is { Length: >= 1 and <= 200 } text
            ? text
            : throw TrackerException.BadRequest($"{field} must have 1 to 200 characters");

    /// <summary>The trimmed text, or null when there is nothing in it.</summary>
    public static string? Optional(string? value) => value?.Trim() is { Length: > 0 } text ? text : null;
}
