using Microsoft.AspNetCore.Diagnostics;

namespace Dojo;

/// <summary>Problem details (RFC 9457) for the errors of the billing API.</summary>
public sealed class ApiProblems : IExceptionHandler
{
    private const string Types = "https://api.dojo.example/problems/";

    public async ValueTask<bool> TryHandleAsync(
        HttpContext context, Exception exception, CancellationToken cancellationToken)
    {
        IResult problem;
        switch (exception)
        {
            // Written for you, and correct: keep these two.
            case UnauthorizedException:
                context.Response.Headers.WWWAuthenticate = "Bearer error=\"invalid_token\"";
                problem = Problem(401, "unauthorized", "Unauthorized", exception.Message);
                break;
            case BadHttpRequestException:
                problem = Problem(400, "invalid-request", "Invalid request", exception.Message);
                break;

            // So that support can debug from the screenshot (added during an incident).
            default:
                problem = Problem(500, "internal-error", "Internal Server Error", exception.ToString());
                break;
        }

        await problem.ExecuteAsync(context);
        return true;
    }

    private static IResult Problem(int status, string type, string title, string detail, string? instance = null) =>
        Results.Problem(detail, instance, status, title, Types + type);
}
