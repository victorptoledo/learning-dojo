using Microsoft.AspNetCore.Http.Headers;
using Microsoft.Net.Http.Headers;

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

        app.MapGet("/documents/{id}", (string id, HttpContext context) =>
        {
            var document = WithValidators(context.Response, store.Get(id));
            return IsCurrent(document, context.Request.GetTypedHeaders())
                ? Results.StatusCode(StatusCodes.Status304NotModified)
                : Results.Ok(document);
        });
        app.MapPost("/documents", (DocumentRequest request, HttpContext context) =>
        {
            var (title, body) = request.Validated();
            var document = WithValidators(context.Response, store.Create(title, body));
            return Results.Created($"/documents/{document.Id}", document);
        });
        app.MapPut("/documents/{id}", (string id, DocumentRequest request, HttpContext context) =>
        {
            var read = Matching(store.Get(id), context.Request.GetTypedHeaders());
            var (title, body) = request.Validated();
            return WithValidators(context.Response, store.Replace(read, title, body));
        });
        app.MapDelete("/documents/{id}", (string id, HttpContext context) =>
        {
            store.Delete(Matching(store.Get(id), context.Request.GetTypedHeaders()));
            return Results.NoContent();
        });
        return app;
    }

    private static EntityTagHeaderValue ETagOf(Document document) => new($"\"{document.Version}\"");

    private static Document WithValidators(HttpResponse response, Document document)
    {
        var headers = response.GetTypedHeaders();
        headers.ETag = ETagOf(document);
        headers.LastModified = document.UpdatedAt;
        headers.CacheControl = new CacheControlHeaderValue { NoCache = true, Private = true };
        return document;
    }

    /// <summary>True if the client already has this version of the document.</summary>
    private static bool IsCurrent(Document document, RequestHeaders headers) =>
        headers.IfNoneMatch.Count > 0
            ? Lists(headers.IfNoneMatch, document, useStrongComparison: false)
            : document.UpdatedAt <= headers.IfModifiedSince;

    /// <summary>The document, if it is the one the client read. A weak tag never matches.</summary>
    private static Document Matching(Document document, RequestHeaders headers)
    {
        if (headers.IfMatch.Count == 0)
        {
            throw new PreconditionRequiredException();
        }

        return Lists(headers.IfMatch, document, useStrongComparison: true)
            ? document
            : throw new PreconditionFailedException(document.Id);
    }

    private static bool Lists(IList<EntityTagHeaderValue> tags, Document document, bool useStrongComparison) =>
        tags.Any(tag => tag.Equals(EntityTagHeaderValue.Any) || tag.Compare(ETagOf(document), useStrongComparison));
}
