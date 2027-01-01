namespace Dojo;

/// <summary>What can go wrong, and the status of its answer.</summary>
public sealed class TrackerException : Exception
{
    private TrackerException(int status, string message)
        : base(message) => Status = status;

    public int Status { get; }

    public static TrackerException BadRequest(string message) => new(400, message);

    public static TrackerException ProjectNotFound(string key) => new(404, $"project {key} not found");

    public static TrackerException IssueNotFound(string key, int number) =>
        new(404, $"issue {key}-{number} not found");

    public static TrackerException DuplicateProject(string key) => new(409, $"project {key} already exists");

    public static TrackerException Stale(int current) =>
        new(412, $"the issue changed; its version is now {current}");

    public static TrackerException IfMatchRequired() => new(428, "send If-Match with the issue's ETag");
}
