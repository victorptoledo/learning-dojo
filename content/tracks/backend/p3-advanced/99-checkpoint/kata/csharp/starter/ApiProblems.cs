using Microsoft.AspNetCore.Diagnostics;
using System.Globalization;

namespace Dojo;

/// <summary>Problem details for the errors of the API. Written for you.</summary>
public sealed class ApiProblems : IExceptionHandler
{
    public async ValueTask<bool> TryHandleAsync(
        HttpContext context, Exception exception, CancellationToken cancellationToken)
    {
        int? status = exception switch
        {
            StatementsException refused => refused.Status,
            UnknownCurrencyException => 400,
            BadHttpRequestException bad => bad.StatusCode,
            _ => null,
        };
        if (status is null)
        {
            return false;
        }

        if (exception is StatementsException { RetryAfter: { } wait })
        {
            context.Response.Headers.RetryAfter = wait.TotalSeconds.ToString("0", CultureInfo.InvariantCulture);
        }

        await Results.Problem(exception.Message, statusCode: status).ExecuteAsync(context);
        return true;
    }
}
