using System.Collections.Immutable;

namespace Dojo;

/// <summary>What an endpoint answers. A 5xx status means that nothing was done. Written for you.</summary>
public sealed record Reply(int Status, object Body) : IResult
{
    public ImmutableDictionary<string, string> Headers { get; init; } = ImmutableDictionary<string, string>.Empty;

    public Task ExecuteAsync(HttpContext httpContext)
    {
        foreach (var (name, value) in Headers)
        {
            httpContext.Response.Headers[name] = value;
        }

        var contentType = Status < 400 ? "application/json" : "application/problem+json";
        return Results.Json(Body, contentType: contentType, statusCode: Status).ExecuteAsync(httpContext);
    }
}
