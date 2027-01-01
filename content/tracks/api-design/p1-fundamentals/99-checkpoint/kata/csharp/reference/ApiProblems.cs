using Microsoft.AspNetCore.Diagnostics;

namespace Dojo;

/// <summary>Turns every exception into an RFC 9457 problem detail.</summary>
public sealed class ApiProblems : IExceptionHandler
{
    /// <summary>The base of every problem type URI.</summary>
    public const string Types = "https://api.dojo.example/problems/";

    public async ValueTask<bool> TryHandleAsync(
        HttpContext context, Exception exception, CancellationToken cancellationToken)
    {
        IResult Problem(int status, string type, string title, string detail, Dictionary<string, object?>? extensions = null) =>
            Results.Problem(detail, context.Request.Path, status, title, Types + type, extensions);

        var problem = exception switch
        {
            OrderNotFoundException => Problem(404, "order-not-found", "Order not found", exception.Message),
            OrderNotCancellableException =>
                Problem(409, "order-not-cancellable", "Order cannot be cancelled", exception.Message),
            InvalidParameterException e => Problem(
                400, "invalid-parameter", "Invalid query parameter", e.Message, new() { ["parameter"] = e.Parameter }),
            InvalidRequestException e => Problem(
                400, "validation-error", "Invalid request", Count(e.Errors.Count), new()
                {
                    ["errors"] = e.Errors.OrderBy(error => error.Pointer, StringComparer.Ordinal),
                }),
            _ => null,
        };
        if (problem is null)
        {
            return false;
        }

        await problem.ExecuteAsync(context);
        return true;
    }

    private static string Count(int errors) => $"the request has {errors} invalid field{(errors == 1 ? "" : "s")}";
}
