using Microsoft.AspNetCore.WebUtilities;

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

        app.MapGet("/events", (HttpContext context, string? type, string? cursor, int limit = 20) =>
        {
            if (limit is < 1 or > 100)
            {
                throw new InvalidParameterException("limit", "limit must be between 1 and 100");
            }

            var after = cursor is null ? null : Cursor.Decode(cursor, type);
            var window = store.All()
                .Where(e => type is null || e.Type == type)
                .Where(e => after is null || after.IsBefore(e))
                .OrderByDescending(e => e.OccurredAt)
                .ThenByDescending(e => e.Id)
                .Take(limit + 1) // one more than asked tells whether another page exists
                .ToList();
            var data = window.Take(limit).ToList();
            var next = window.Count > limit ? new Cursor(data[^1].OccurredAt, data[^1].Id, type).Encode() : null;
            if (next is not null)
            {
                context.Response.Headers.Link = $"<{WithCursor(context.Request, next)}>; rel=\"next\"";
            }

            return new FeedPage(data, next);
        });
        return app;
    }

    private static string WithCursor(HttpRequest request, string cursor)
    {
        var query = QueryHelpers.ParseQuery(request.QueryString.Value);
        query["cursor"] = cursor;
        return QueryHelpers.AddQueryString($"{request.Scheme}://{request.Host}{request.Path}", query);
    }
}
