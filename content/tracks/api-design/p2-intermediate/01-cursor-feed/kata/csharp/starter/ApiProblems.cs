using Microsoft.AspNetCore.Diagnostics;

namespace Dojo;

/// <summary>Problem details for the feed's errors. Written for you.</summary>
public sealed class ApiProblems : IExceptionHandler
{
    public const string Types = "https://api.dojo.example/problems/";

    public async ValueTask<bool> TryHandleAsync(
        HttpContext context, Exception exception, CancellationToken cancellationToken)
    {
        IResult Problem(string type, string title, Dictionary<string, object?>? extensions = null) =>
            Results.Problem(exception.Message, context.Request.Path, 400, title, Types + type, extensions);

        var problem = exception switch
        {
            InvalidCursorException => Problem("invalid-cursor", "Invalid cursor"),
            InvalidParameterException e =>
                Problem("invalid-parameter", "Invalid query parameter", new() { ["parameter"] = e.Parameter }),
            _ => null,
        };
        if (problem is null)
        {
            return false;
        }

        await problem.ExecuteAsync(context);
        return true;
    }
}
