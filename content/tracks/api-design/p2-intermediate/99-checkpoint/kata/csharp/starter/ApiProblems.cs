using Microsoft.AspNetCore.Diagnostics;

namespace Dojo;

/// <summary>Problem details. Written for you.</summary>
public sealed class ApiProblems : IExceptionHandler
{
    public async ValueTask<bool> TryHandleAsync(
        HttpContext context, Exception exception, CancellationToken cancellationToken)
    {
        (int Status, string Type, string Title)? found = exception switch
        {
            CustomerNotFoundException => (404, "customer-not-found", "Customer not found"),
            InvalidRequestException => (400, "validation-error", "Invalid request"),
            _ => null,
        };
        if (found is not var (status, type, title))
        {
            return false;
        }

        await Results.Problem(
            exception.Message, context.Request.Path, status, title, $"https://api.dojo.example/problems/{type}")
            .ExecuteAsync(context);
        return true;
    }
}
