namespace Dojo;

/// <summary>The catalog as resources: the collection /products and one /products/{id} per product.</summary>
public static class CatalogApi
{
    public static WebApplication Build(WebApplicationBuilder builder, ProductStore store)
    {
        var app = builder.Build();
        app.MapGet("/products", (string? category) => category is null ? store.All() : store.InCategory(category));
        app.MapGet("/products/{id:long}", (long id) => Found(store.Find(id)));
        app.MapPost("/products", (ProductRequest body, HttpRequest request) =>
        {
            if (!body.IsValid())
            {
                return Results.BadRequest();
            }

            var product = store.Create(body);
            return Results.Created($"{request.Scheme}://{request.Host}/products/{product.Id}", product);
        });
        app.MapPut("/products/{id:long}", (long id, ProductRequest body) =>
            body.IsValid() ? Found(store.Replace(id, body)) : Results.BadRequest());
        app.MapDelete("/products/{id:long}", (long id) =>
            store.Delete(id) ? Results.NoContent() : Results.NotFound());
        return app;
    }

    private static IResult Found(Product? product) => product is null ? Results.NotFound() : Results.Ok(product);
}
