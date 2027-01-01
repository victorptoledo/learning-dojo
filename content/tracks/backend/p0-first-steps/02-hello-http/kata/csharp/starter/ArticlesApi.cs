namespace Dojo;

/// <summary>GET, HEAD and PUT /articles/{id}, with the HTTP rules of the README.</summary>
public static class ArticlesApi
{
    public static WebApplication Build(WebApplicationBuilder builder, ArticleStore store)
    {
        var app = builder.Build();
        // TODO: map the endpoints.
        return app;
    }
}
