using System.Text.Json.Nodes;

namespace Dojo;

/// <summary>The HTTP side of the issue tracker.</summary>
public static class TrackerApi
{
    public static WebApplication Build(WebApplicationBuilder builder, Tracker tracker)
    {
        builder.Services.AddProblemDetails();
        builder.Services.AddExceptionHandler<ApiProblems>();
        var app = builder.Build();
        app.UseExceptionHandler();
        app.UseStatusCodePages();

        app.MapPost("/projects", (NewProject request) =>
        {
            var project = request.Validated();
            tracker.CreateProject(project);
            return Results.Json(project, statusCode: StatusCodes.Status201Created);
        });

        var issues = app.MapGroup("/projects/{key}/issues");
        issues.MapPost("/", (string key, NewIssue request, HttpResponse response) =>
        {
            var (title, assignee) = request.Validated();
            var issue = WithETag(response, tracker.CreateIssue(key, title, assignee));
            return Results.Created($"/projects/{key}/issues/{issue.Number}", issue);
        });
        issues.MapGet("/", (string key, string? status, string? assignee, int page = 0, int size = 20) =>
        {
            if (page < 0 || size is < 1 or > 50)
            {
                throw TrackerException.BadRequest("page must be 0 or more and size 1 to 50");
            }

            return tracker.Search(key, StatusIn(status), assignee, page, size);
        });
        issues.MapGet("/{number:int}", (string key, int number, HttpResponse response) =>
            WithETag(response, tracker.Get(key, number)));
        issues.MapPatch("/{number:int}", (string key, int number, JsonObject patch, HttpContext context) =>
                WithETag(context.Response, tracker.Patch(key, number, VersionIn(context.Request), patch)))
            .Accepts<JsonObject>("application/merge-patch+json", "application/json");
        return app;
    }

    private static Issue WithETag(HttpResponse response, Issue issue)
    {
        response.Headers.ETag = $"\"{issue.Version}\"";
        return issue;
    }

    private static IssueStatus? StatusIn(string? text) =>
        text is null ? null
        : IssueStatuses.TryParse(text, out var status) ? status
        : throw TrackerException.BadRequest($"unknown status {text}");

    /// <summary>"3" is 3, and a text that is not a number is a version that never matches.</summary>
    private static int? VersionIn(HttpRequest request) =>
        request.Headers.IfMatch is not [{ } ifMatch] ? null
        : int.TryParse(ifMatch.Trim('"'), out var version) ? version
        : -1;
}
