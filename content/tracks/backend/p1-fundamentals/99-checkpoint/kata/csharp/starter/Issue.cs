using System.Text.Json.Serialization;

namespace Dojo;

public sealed record Project(string Key, string Name);

/// <summary>An issue; the version grows by one on every change.</summary>
public sealed record Issue(string Key, int Number, string Title, IssueStatus Status, string? Assignee, int Version);

/// <summary>One page of a list; Total counts the issues of every page.</summary>
public sealed record IssuePage(IReadOnlyList<Issue> Items, int Page, int Size, int Total);

/// <summary>OPEN, IN_PROGRESS and DONE in JSON and in a query.</summary>
[JsonConverter(typeof(JsonStringEnumConverter<IssueStatus>))]
public enum IssueStatus
{
    [JsonStringEnumMemberName("OPEN")]
    Open,

    [JsonStringEnumMemberName("IN_PROGRESS")]
    InProgress,

    [JsonStringEnumMemberName("DONE")]
    Done,
}

public static class IssueStatuses
{
    /// <summary>Reads OPEN, IN_PROGRESS or DONE; false for anything else.</summary>
    public static bool TryParse(string? text, out IssueStatus status)
    {
        IssueStatus? found = text switch
        {
            "OPEN" => IssueStatus.Open,
            "IN_PROGRESS" => IssueStatus.InProgress,
            "DONE" => IssueStatus.Done,
            _ => null,
        };
        status = found ?? default;
        return found is not null;
    }
}
