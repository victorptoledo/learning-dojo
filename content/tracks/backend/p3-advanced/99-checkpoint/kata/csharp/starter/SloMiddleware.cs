namespace Dojo;

/// <summary>Records each request to /accounts as good (below 500) or bad.</summary>
public sealed class SloMiddleware(RequestDelegate next, SloTracker tracker)
{
    private readonly SloTracker tracker = tracker;

    /// <summary>ASP.NET Core calls it for every request.</summary>
    public Task InvokeAsync(HttpContext context)
    {
        // TODO: record the request if it is one to /accounts.
        return next(context);
    }
}
