using System.Text.Json.Nodes;

namespace Dojo;

/// <summary>The rules of the issue tracker, with everything in memory.</summary>
public sealed class Tracker
{
    private readonly Lock gate = new();
    private readonly Dictionary<string, (Project Project, List<Issue> Issues)> projects = [];

    public void CreateProject(Project project)
    {
        lock (gate)
        {
            if (!projects.TryAdd(project.Key, (project, [])))
            {
                throw TrackerException.DuplicateProject(project.Key);
            }
        }
    }

    public Issue CreateIssue(string projectKey, string title, string? assignee)
    {
        lock (gate)
        {
            var issues = IssuesOf(projectKey);
            var number = issues.Count + 1;
            var issue = new Issue($"{projectKey}-{number}", number, title, IssueStatus.Open, assignee, 0);
            issues.Add(issue);
            return issue;
        }
    }

    public Issue Get(string projectKey, int number)
    {
        lock (gate)
        {
            return IssuesOf(projectKey).ElementAtOrDefault(number - 1)
                ?? throw TrackerException.IssueNotFound(projectKey, number);
        }
    }

    public IssuePage Search(string projectKey, IssueStatus? status, string? assignee, int page, int size)
    {
        lock (gate)
        {
            var found = IssuesOf(projectKey)
                .Where(issue => status is null || issue.Status == status)
                .Where(issue => assignee is null || issue.Assignee == assignee)
                .ToList();
            return new IssuePage([.. found.Skip(page * size).Take(size)], page, size, found.Count);
        }
    }

    /// <summary>Applies a merge patch if the expected version is the issue's current version.</summary>
    public Issue Patch(string projectKey, int number, int? expectedVersion, JsonObject patch)
    {
        lock (gate)
        {
            var issue = Get(projectKey, number);
            if (expectedVersion is null)
            {
                throw TrackerException.IfMatchRequired();
            }

            if (expectedVersion != issue.Version)
            {
                throw TrackerException.Stale(issue.Version);
            }

            return IssuesOf(projectKey)[number - 1] = Apply(patch, issue) with { Version = issue.Version + 1 };
        }
    }

    /// <summary>A copy of the issue with the fields of the patch, or a TrackerException (400).</summary>
    private static Issue Apply(JsonObject patch, Issue issue)
    {
        foreach (var (name, value) in patch)
        {
            var text = value is JsonValue json && json.TryGetValue(out string? found) ? found : null;
            issue = name switch
            {
                "title" when !string.IsNullOrWhiteSpace(text) => issue with { Title = text.Trim() },
                "title" => throw TrackerException.BadRequest("title must not be blank"),
                "status" when IssueStatuses.TryParse(text, out var status) => issue with { Status = status },
                "status" => throw TrackerException.BadRequest($"unknown status {value}"),
                "assignee" when value is null || text is not null => issue with { Assignee = Texts.Optional(text) },
                _ => throw TrackerException.BadRequest($"cannot change {name}"),
            };
        }

        return issue;
    }

    private List<Issue> IssuesOf(string projectKey) =>
        projects.TryGetValue(projectKey, out var found)
            ? found.Issues
            : throw TrackerException.ProjectNotFound(projectKey);
}
