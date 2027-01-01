using System.Collections.Concurrent;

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

public sealed record ExportView(string Id, string Dataset, string Format, string Status, string ResultUrl);

/// <summary>
/// The first version, written in a hurry: the key travels in the query string, the export runs
/// inside the request (minutes, in production), and any partner can read any export.
/// </summary>
public static class ExportsApi
{
    public static WebApplication Build(
        WebApplicationBuilder builder, Partners partners, Exporter exporter, BackgroundJobs jobs, WebhookSender sender,
        Ticker ticker)
    {
        builder.Services.AddProblemDetails();
        builder.Services.AddExceptionHandler<ApiProblems>();
        var app = builder.Build();
        app.UseExceptionHandler();
        app.UseStatusCodePages();

        var exports = new ConcurrentDictionary<string, ExportView>();
        app.MapPost("/exports", async (string apiKey, ExportRequest request) =>
        {
            if (partners.Authenticate(apiKey) is null)
            {
                return Results.Unauthorized();
            }

            var (dataset, format) = request.Validated();
            var id = $"exp_{exports.Count + 1}";
            var resultUrl = await exporter.RunAsync(id, dataset, format);
            return Results.Ok(exports[id] = new ExportView(id, dataset, format, "SUCCEEDED", resultUrl));
        });
        app.MapGet("/exports/{id}", (string id) =>
            exports.TryGetValue(id, out var export) ? Results.Ok(export) : Results.NotFound());
        return app;
    }
}
