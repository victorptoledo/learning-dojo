using Microsoft.AspNetCore.Diagnostics;

namespace Dojo;

/// <summary>Problem details for the order errors. Written for you.</summary>
public sealed class ApiProblems : IExceptionHandler
{
    public async ValueTask<bool> TryHandleAsync(
        HttpContext context, Exception exception, CancellationToken cancellationToken)
    {
        int? status = exception switch
        {
            OrderRefusedException => StatusCodes.Status422UnprocessableEntity,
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
