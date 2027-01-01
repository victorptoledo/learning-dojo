namespace Dojo;

/// <summary>One page of the feed; NextCursor is null on the last page.</summary>
public sealed record FeedPage(IReadOnlyList<Event> Data, string? NextCursor);

/// <summary>GET /events, newest first.</summary>
public static class FeedApi
{
    public static WebApplication Build(WebApplicationBuilder builder, EventStore store)
    {
        builder.Services.AddProblemDetails();
        builder.Services.AddExceptionHandler<ApiProblems>();
        var app = builder.Build();
        app.UseExceptionHandler();
        app.UseStatusCodePages();

        // TODO: replace the offset with an opaque cursor, and add the Link header.
        app.MapGet("/events", (string? type, int offset = 0, int limit = 20) =>
        {
            var matching = store.All()
                .Where(e => type is null || e.Type == type)
                .OrderByDescending(e => e.OccurredAt)
                .ThenByDescending(e => e.Id)
                .ToList();
            var end = offset + limit;
            var next = end < matching.Count ? $"{end}" : null;
            return new FeedPage([.. matching.Skip(offset).Take(limit)], next);
        });
        return app;
    }
}
