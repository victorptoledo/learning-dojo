using Microsoft.AspNetCore.Diagnostics;

namespace Dojo;

/// <summary>Problem details for the errors. Written for you.</summary>
public sealed class ApiProblems : IExceptionHandler
{
    public const string Types = "https://api.dojo.example/problems/";

    public async ValueTask<bool> TryHandleAsync(
        HttpContext context, Exception exception, CancellationToken cancellationToken)
    {
        // RetryAfter in seconds: the client can send the same request with the same key again.
        (int Status, string Type, string Title, int? RetryAfter)? found = exception switch
        {
            KeyMissingException => (400, "idempotency-key-missing", "Idempotency key missing", null),
            KeyReusedException => (422, "idempotency-key-reused", "Idempotency key reused", null),
            RequestInProgressException => (409, "request-in-progress", "Request in progress", 1),
            GatewayUnavailableException => (503, "gateway-unavailable", "Payment gateway unavailable", 2),
            _ => null,
        };
        if (found is not var (status, type, title, retryAfter))
        {
            return false;
        }

        if (retryAfter is not null)
        {
            context.Response.Headers.RetryAfter = $"{retryAfter}";
        }

        await Results.Problem(exception.Message, context.Request.Path, status, title, Types + type).ExecuteAsync(context);
        return true;
    }
}
