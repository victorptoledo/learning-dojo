using Microsoft.AspNetCore.Diagnostics;

namespace Dojo;

/// <summary>Turns every exception into an RFC 9457 problem detail.</summary>
public sealed class ApiProblems(ILogger<ApiProblems> logger) : IExceptionHandler
{
    /// <summary>The base of every problem type URI.</summary>
    public const string Types = "https://api.dojo.example/problems/";

    public async ValueTask<bool> TryHandleAsync(
        HttpContext context, Exception exception, CancellationToken cancellationToken)
    {
        await ProblemFor(exception, context.Request.Path).ExecuteAsync(context);
        return true;
    }

    private IResult ProblemFor(Exception exception, string path)
    {
        switch (exception)
        {
            case AccountNotFoundException:
                return Problem(404, "account-not-found", "Account not found", exception.Message, path);
            case AccountFrozenException:
                return Problem(409, "account-frozen", "Account frozen", exception.Message, path);
            case InsufficientFundsException e:
                return Problem(422, "insufficient-funds", "Insufficient funds", e.Message, path, new()
                {
                    ["balance"] = e.BalanceCents,
                    ["requested"] = e.RequestedCents,
                });
            case InvalidRequestException e:
                var errors = e.Errors.OrderBy(error => error.Pointer, StringComparer.Ordinal).ToList();
                var detail = $"the request has {errors.Count} invalid field{(errors.Count == 1 ? "" : "s")}";
                return Problem(400, "validation-error", "Invalid request", detail, path, new() { ["errors"] = errors });
            default:
                // Anything else is our bug: log it, and tell the client nothing about our internals.
                logger.LogError(exception, "unexpected error on {Path}", path);
                return Results.Problem("an unexpected error occurred", path, 500, "Internal Server Error", "about:blank");
        }
    }

    private static IResult Problem(
        int status, string type, string title, string detail, string path, Dictionary<string, object?>? extensions = null) =>
        Results.Problem(detail, path, status, title, Types + type, extensions);
}
