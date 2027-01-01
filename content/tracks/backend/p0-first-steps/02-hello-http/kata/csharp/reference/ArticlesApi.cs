namespace Dojo;

/// <summary>GET, HEAD and PUT /articles/{id}, with the HTTP rules of the README.</summary>
public static class ArticlesApi
{
    public static WebApplication Build(WebApplicationBuilder builder, ArticleStore store)
    {
        var app = builder.Build();

        app.MapMethods("/articles/{id:long}", ["GET", "HEAD"], (long id, HttpContext context) =>
        {
            if (store.Find(id) is not { } article)
            {
                return Results.NotFound();
            }

            context.Response.Headers.ETag = ETagOf(article);
            if (context.Request.Headers.IfNoneMatch == ETagOf(article))
            {
                return Results.StatusCode(StatusCodes.Status304NotModified);
            }

            context.Response.Headers.CacheControl = "max-age=60";
            return Results.Ok(article);
        });

        app.MapPut("/articles/{id:long}", (long id, ArticleUpdate update, HttpContext context) =>
        {
            if (store.Find(id) is not { } article)
            {
                return Results.NotFound();
            }

            var ifMatch = context.Request.Headers.IfMatch;
            if (ifMatch.Count > 0 && ifMatch != ETagOf(article))
            {
                return Results.StatusCode(StatusCodes.Status412PreconditionFailed);
            }

            var saved = store.Update(article, update);
            context.Response.Headers.ETag = ETagOf(saved);
            return Results.Ok(saved);
        });
        return app;
    }

    private static string ETagOf(Article article) => $"\"v{article.Version}\"";
}
