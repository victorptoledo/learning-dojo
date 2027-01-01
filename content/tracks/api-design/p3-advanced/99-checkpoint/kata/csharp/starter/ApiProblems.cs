using Microsoft.AspNetCore.Diagnostics;

namespace Dojo;

/// <summary>
/// Problem details (RFC 9457). Invalid requests already get theirs; add what the rules need.
/// </summary>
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
            default:
                return false;
        }
    }

    private static IResult Problem(int status, string type, string title, string detail) =>
        Results.Problem(detail, null, status, title, Types + type);
}
