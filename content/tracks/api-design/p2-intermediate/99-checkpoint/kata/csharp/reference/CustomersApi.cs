using Microsoft.Net.Http.Headers;

namespace Dojo;

/// <summary>The customers API, in two versions: the same customers in two representations.</summary>
public static class CustomersApi
{
    public static WebApplication Build(WebApplicationBuilder builder, CustomerStore store)
    {
        builder.Services.AddProblemDetails();
        builder.Services.AddExceptionHandler<ApiProblems>();
        var app = builder.Build();
        app.UseExceptionHandler();
        app.UseStatusCodePages();
        app.MapVersion1(store);
        app.MapVersion2(store);
        return app;
    }

    /// <summary>Sets the ETag, and answers with the body, or with a 304 when the client already has it.</summary>
    public static IResult Represent(HttpContext context, string etag, object body)
    {
        var tag = new EntityTagHeaderValue($"\"{etag}\"");
        context.Response.GetTypedHeaders().ETag = tag;
        var known = context.Request.GetTypedHeaders().IfNoneMatch;
        return known.Any(other => other.Equals(EntityTagHeaderValue.Any) || other.Compare(tag, useStrongComparison: false))
            ? Results.StatusCode(StatusCodes.Status304NotModified)
            : Results.Ok(body);
    }
}
