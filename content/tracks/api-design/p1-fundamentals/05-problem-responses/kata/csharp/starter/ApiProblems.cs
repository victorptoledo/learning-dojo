using Microsoft.AspNetCore.Diagnostics;

namespace Dojo;

/// <summary>Turns every exception into an RFC 9457 problem detail.</summary>
public sealed class ApiProblems : IExceptionHandler
{
    /// <summary>The base of every problem type URI.</summary>
    public const string Types = "https://api.dojo.example/problems/";

    public ValueTask<bool> TryHandleAsync(HttpContext context, Exception exception, CancellationToken cancellationToken)
    {
        throw new NotImplementedException("todo answer each kind of exception with its problem; see the README");
    }
}
