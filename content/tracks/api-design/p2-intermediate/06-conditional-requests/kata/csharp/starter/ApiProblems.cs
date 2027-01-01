using Microsoft.AspNetCore.Diagnostics;

namespace Dojo;

/// <summary>Problem details for the documents API. Written for you.</summary>
public sealed class ApiProblems : IExceptionHandler
{
    public async ValueTask<bool> TryHandleAsync(
        HttpContext context, Exception exception, CancellationToken cancellationToken)
    {
        (int Status, string Type, string Title)? found = exception switch
        {
            DocumentNotFoundException => (404, "document-not-found", "Document not found"),
            PreconditionRequiredException => (428, "precondition-required", "Precondition required"),
            PreconditionFailedException => (412, "precondition-failed", "Precondition failed"),
            BadHttpRequestException => (400, "invalid-request", "Invalid request"),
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
