namespace Dojo;

/// <summary>The HTTP side of the url shortener.</summary>
public static class LinksApi
{
    public static WebApplication Build(WebApplicationBuilder builder, Shortener shortener)
    {
        builder.Services.AddProblemDetails();
        builder.Services.AddExceptionHandler<ApiProblems>();
        var app = builder.Build();
        app.UseExceptionHandler();
        app.UseStatusCodePages();

        app.MapPost("/links", (NewLink request) =>
        {
            var link = shortener.Create(request);
            return Results.Created($"/links/{link.Code}", link);
        });
        app.MapGet("/links/top", (int limit = 10) => limit is >= 1 and <= 100
            ? shortener.Top(limit)
            : throw new BadHttpRequestException("limit must be 1 to 100"));
        app.MapGet("/links/{code}", (string code) => shortener.Find(code));
        app.MapGet("/{code}", (string code) => Results.Redirect(shortener.Follow(code)));
        return app;
    }
}
