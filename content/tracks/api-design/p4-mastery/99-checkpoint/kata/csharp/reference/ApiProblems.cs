using Microsoft.AspNetCore.Diagnostics;

namespace Dojo;

/// <summary>Problem details (RFC 9457): precise for the client's mistakes, silent about our own.</summary>
public sealed class ApiProblems(ILogger<ApiProblems> logger) : IExceptionHandler
{
    private const string Types = "https://api.dojo.example/problems/";

    public async ValueTask<bool> TryHandleAsync(
        HttpContext context, Exception exception, CancellationToken cancellationToken)
    {
        IResult problem;
        switch (exception)
        {
            case UnauthorizedException:
                context.Response.Headers.WWWAuthenticate = "Bearer error=\"invalid_token\"";
                problem = Problem(401, "unauthorized", "Unauthorized", exception.Message);
                break;
            case BadHttpRequestException:
                problem = Problem(400, "invalid-request", "Invalid request", exception.Message);
                break;
            case ClientMistakeException mistake:
                problem = Problem(mistake.Status, mistake.Type, mistake.Title, mistake.Message);
                break;
            case GatewayUnavailableException:
                context.Response.Headers.RetryAfter = "30";
                problem = Problem(
                    503, "payment-provider-unavailable", "Payment provider unavailable",
                    "the provider is not answering; nothing was charged, retry later with the same key");
                break;

            // Our own bugs: log everything, tell the client nothing but an id to quote.
            default:
                var incident = $"urn:uuid:{Guid.NewGuid()}";
                logger.LogError(exception, "unexpected error {Incident}", incident);
                problem = Problem(
                    500, "internal-error", "Internal Server Error",
                    "something went wrong on our side; quote the instance if you contact support", incident);
                break;
        }

        await problem.ExecuteAsync(context);
        return true;
    }

    private static IResult Problem(int status, string type, string title, string detail, string? instance = null) =>
        Results.Problem(detail, instance, status, title, Types + type);
}
