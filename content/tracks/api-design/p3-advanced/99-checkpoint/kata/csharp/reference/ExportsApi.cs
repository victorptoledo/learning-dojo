using System.Text.Json.Serialization;

namespace Dojo;

/// <summary>The body of a new export. A field that is not in the JSON is null.</summary>
public sealed record ExportRequest(string? Dataset, string? Format)
{
    /// <summary>The values, or a BadHttpRequestException (400).</summary>
    public (string Dataset, string Format) Validated() =>
        Dataset is "orders" or "customers" or "invoices" && Format is "csv" or "ndjson"
            ? (Dataset, Format)
            : throw new BadHttpRequestException(
                "send a dataset (orders, customers or invoices) and a format (csv or ndjson)");
}

/// <summary>The wire format: fields without a value are left out.</summary>
public sealed record ExportView(
    string Id,
    string Dataset,
    string Format,
    string Status,
    [property: JsonIgnore(Condition = JsonIgnoreCondition.WhenWritingNull)] string? ResultUrl,
    [property: JsonIgnore(Condition = JsonIgnoreCondition.WhenWritingNull)] ExportError? Error)
{
    public static ExportView Of(Export export) =>
        new(export.Id, export.Dataset, export.Format, export.Status, export.ResultUrl, export.Error);
}

/// <summary>Exports for partners: started with 202, polled on their status resource.</summary>
public static class ExportsApi
{
    private const string PollSeconds = "5";

    public static WebApplication Build(
        WebApplicationBuilder builder, Partners partners, Exporter exporter, BackgroundJobs jobs, WebhookSender sender,
        Ticker ticker)
    {
        builder.Services.AddProblemDetails();
        builder.Services.AddExceptionHandler<ApiProblems>();
        var app = builder.Build();
        app.UseExceptionHandler();
        app.UseStatusCodePages();
        app.UsePartnerAccess(partners, new RateLimiter(ticker));

        var exports = new Exports(exporter, jobs, new WebhookPublisher(sender, jobs, ticker));
        app.MapPost("/exports", (HttpContext context, ExportRequest request) =>
        {
            var (dataset, format) = request.Validated();
            var export = exports.Start(context.Partner(), dataset, format);
            context.Response.Headers.RetryAfter = PollSeconds;
            return Results.Accepted($"/exports/{export.Id}", ExportView.Of(export));
        }).WithMetadata(new RequiredScope("exports:write"));

        app.MapGet("/exports/{id}", (HttpContext context, string id) =>
        {
            var export = exports.Find(context.Partner(), id);
            if (export.Status == Export.Running)
            {
                context.Response.Headers.RetryAfter = PollSeconds;
            }

            return ExportView.Of(export);
        }).WithMetadata(new RequiredScope("exports:read"));
        return app;
    }
}
