namespace Dojo;

/// <summary>The catalog as it was first written: one POST per action, and always 200 OK.</summary>
public static class CatalogApi
{
    public static WebApplication Build(WebApplicationBuilder builder, ProductStore store)
    {
        var app = builder.Build();

        // TODO: replace these endpoints with the resources of the README.
        app.MapPost("/getProducts", () => Results.Ok(new { Ok = true, Products = store.All() }));
        app.MapPost("/getProduct", (ById body) => store.Find(body.Id) is { } product
            ? Results.Ok(new { Ok = true, Product = product })
            : Results.Ok(new { Ok = false, Error = "no such product" }));
        app.MapPost("/createProduct", (ProductRequest request) => request.IsValid()
            ? Results.Ok(new { Ok = true, Product = store.Create(request) })
            : Results.Ok(new { Ok = false, Error = "invalid product" }));
        app.MapPost("/deleteProduct", (ById body) => Results.Ok(new { Ok = store.Delete(body.Id) }));
        return app;
    }

    private sealed record ById(long Id);
}
