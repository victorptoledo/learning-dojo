using Microsoft.AspNetCore.Diagnostics;

namespace Dojo;

/// <summary>Problem details for the tracker errors. Written for you.</summary>
public sealed class ApiProblems : IExceptionHandler
{
    public async ValueTask<bool> TryHandleAsync(
        HttpContext context, Exception exception, CancellationToken cancellationToken)
    {
        int? status = exception switch
        {
            TrackerException refused => refused.Status,
            BadHttpRequestException bad => bad.StatusCode,
            _ => null,
        };
        if (status is null)
        {
            return false;
        }

        await Results.Problem(exception.Message, statusCode: status).ExecuteAsync(context);
        return true;
    }
}
