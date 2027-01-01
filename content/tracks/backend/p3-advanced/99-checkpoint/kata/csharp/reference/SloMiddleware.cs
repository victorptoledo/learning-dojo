namespace Dojo;

/// <summary>Records each request to /accounts as good (below 500) or bad.</summary>
public sealed class SloMiddleware(RequestDelegate next, SloTracker tracker)
{
    /// <summary>ASP.NET Core calls it for every request.</summary>
    public async Task InvokeAsync(HttpContext context)
    {
        if (!context.Request.Path.StartsWithSegments("/accounts"))
        {
            await next(context);
            return;
        }

        var good = false;
        try
        {
            await next(context);
            good = context.Response.StatusCode < 500;
        }
        finally
        {
            tracker.Record(good);
        }
    }
}
