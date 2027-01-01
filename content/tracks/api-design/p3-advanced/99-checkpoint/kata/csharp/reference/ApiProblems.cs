using Microsoft.AspNetCore.Diagnostics;

namespace Dojo;

/// <summary>An exception that knows its whole answer.</summary>
public sealed class ApiProblemException(int status, string type, string title, string detail) : Exception(detail)
{
    public int Status { get; } = status;

    public string Type { get; } = type;

    public string Title { get; } = title;

    public Dictionary<string, string> Headers { get; } = [];
}

/// <summary>Problem details (RFC 9457) for every problem of the exports API.</summary>
public sealed class ApiProblems : IExceptionHandler
{
    public const string Types = "https://api.dojo.example/problems/";

    public async ValueTask<bool> TryHandleAsync(
        HttpContext context, Exception exception, CancellationToken cancellationToken)
    {
        switch (exception)
        {
            case BadHttpRequestException:
                await Problem(400, "invalid-request", "Invalid request", exception.Message).ExecuteAsync(context);
                return true;
            case ApiProblemException problem:
                foreach (var (name, value) in problem.Headers)
                {
                    context.Response.Headers[name] = value;
                }

                await Problem(problem.Status, problem.Type, problem.Title, problem.Message).ExecuteAsync(context);
                return true;
            default:
                return false;
        }
    }

    private static IResult Problem(int status, string type, string title, string detail) =>
        Results.Problem(detail, null, status, title, Types + type);
}
