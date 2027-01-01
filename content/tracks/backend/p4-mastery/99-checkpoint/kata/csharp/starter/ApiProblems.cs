using Microsoft.AspNetCore.Diagnostics;

namespace Dojo;

/// <summary>Problem details for a request that is not valid. Written for you.</summary>
public sealed class ApiProblems : IExceptionHandler
{
    public async ValueTask<bool> TryHandleAsync(
        HttpContext context, Exception exception, CancellationToken cancellationToken)
    {
        if (exception is not BadHttpRequestException bad)
        {
            return false;
        }

        await Results.Problem(bad.Message, statusCode: bad.StatusCode).ExecuteAsync(context);
        return true;
    }
}
