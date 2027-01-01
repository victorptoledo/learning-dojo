using System.Text.Json.Nodes;

namespace Dojo;

/// <summary>The rules of the issue tracker, with everything in memory.</summary>
public sealed class Tracker
{
    public void CreateProject(Project project) =>
        throw new NotImplementedException("todo store the project, unless its key is taken");

    public Issue CreateIssue(string projectKey, string title, string? assignee) =>
        throw new NotImplementedException("todo store an issue with the next number");

    public Issue Get(string projectKey, int number) => throw new NotImplementedException("todo find the issue");

    public IssuePage Search(string projectKey, IssueStatus? status, string? assignee, int page, int size) =>
        throw new NotImplementedException("todo filter the issues and cut one page");

    /// <summary>Applies a merge patch if the expected version is the issue's current version.</summary>
    public Issue Patch(string projectKey, int number, int? expectedVersion, JsonObject patch) =>
        throw new NotImplementedException("todo check the version, then the fields, then store");
}
