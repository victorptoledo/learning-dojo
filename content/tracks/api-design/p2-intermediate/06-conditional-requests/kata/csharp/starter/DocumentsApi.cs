namespace Dojo;

/// <summary>The documents API.</summary>
public static class DocumentsApi
{
    public static WebApplication Build(WebApplicationBuilder builder, DocumentStore store)
    {
        builder.Services.AddProblemDetails();
        builder.Services.AddExceptionHandler<ApiProblems>();
        var app = builder.Build();
        app.UseExceptionHandler();
        app.UseStatusCodePages();

        // TODO: send validators, answer 304 to a client that is up to date, and change a document
        // only for a client that knows its current version.
        app.MapGet("/documents/{id}", (string id) => store.Get(id));
        app.MapPost("/documents", (DocumentRequest request) =>
        {
            var (title, body) = request.Validated();
            var document = store.Create(title, body);
            return Results.Created($"/documents/{document.Id}", document);
        });
        app.MapPut("/documents/{id}", (string id, DocumentRequest request) =>
        {
            var (title, body) = request.Validated();
            return store.Replace(store.Get(id), title, body);
        });
        app.MapDelete("/documents/{id}", (string id) =>
        {
            store.Delete(store.Get(id));
            return Results.NoContent();
        });
        return app;
    }
}
