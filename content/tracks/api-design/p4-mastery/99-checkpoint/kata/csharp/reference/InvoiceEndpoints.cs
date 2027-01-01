using Microsoft.AspNetCore.Http.Extensions;
using System.Buffers.Text;
using System.Globalization;
using System.Text.RegularExpressions;
using System.Text;

namespace Dojo;

/// <summary>The wire format of version 1: money in cents, a calendar day, an instant in UTC.</summary>
public sealed record InvoiceView(
    long Id, string Customer, long AmountCents, string Currency, string Status, DateOnly DueDate, string IssuedAt)
{
    private const string Rfc3339 = "yyyy-MM-dd'T'HH:mm:ss.FFFFFFF'Z'";

    public static InvoiceView Of(Invoice invoice) => new(
        invoice.Id, invoice.Customer, invoice.AmountCents, invoice.Currency, invoice.Status, invoice.DueDate,
        invoice.IssuedAt.ToUniversalTime().ToString(Rfc3339, CultureInfo.InvariantCulture));
}

/// <summary>The body of a new invoice. A field that is not in the JSON is null.</summary>
public sealed record NewInvoice(string? Customer, long? AmountCents, string? Currency, DateOnly? DueDate)
{
    /// <summary>The values, or a BadHttpRequestException (400).</summary>
    public (string Customer, long AmountCents, string Currency, DateOnly DueDate) Validated() =>
        !string.IsNullOrWhiteSpace(Customer) && AmountCents > 0 && Regex.IsMatch(Currency ?? "", "^[A-Z]{3}$") && DueDate is not null
            ? (Customer, AmountCents.Value, Currency!, DueDate.Value)
            : throw new BadHttpRequestException("send a customer, positive amountCents, a currency and a dueDate");
}

public sealed record InvoicePage(IEnumerable<InvoiceView> Data, string? NextCursor);

/// <summary>Invoices: the v1 contract restored, each tenant's own invoices only, in bounded pages.</summary>
public static class InvoiceEndpoints
{
    private const int DefaultLimit = 50;
    private const int MaxLimit = 200;

    public static void MapInvoices(this WebApplication app, InvoiceStore store)
    {
        app.MapGet("/invoices", (HttpContext context, string? cursor, int limit = DefaultLimit) =>
        {
            if (limit is < 1 or > MaxLimit)
            {
                throw new ClientMistakeException(
                    400, "invalid-parameter", "Invalid parameter", $"limit must be between 1 and {MaxLimit}");
            }

            var found = store.OfTenantAfter(context.Tenant(), cursor is null ? 0 : Decode(cursor), limit + 1);
            var page = found.Take(limit).ToList();
            if (found.Count <= limit)
            {
                return new InvoicePage(page.Select(InvoiceView.Of), null);
            }

            var next = Encode(page[^1].Id);
            var query = QueryString.Create("limit", $"{limit}").Add("cursor", next);
            var request = context.Request;
            var url = UriHelper.BuildAbsolute(request.Scheme, request.Host, request.PathBase, request.Path, query);
            context.Response.Headers.Link = $"<{url}>; rel=\"next\"";
            return new InvoicePage(page.Select(InvoiceView.Of), next);
        });

        app.MapGet("/invoices/{id:long}", (HttpContext context, long id) =>
            InvoiceView.Of(store.Owned(context.Tenant(), id)));

        app.MapPost("/invoices", (HttpContext context, NewInvoice request) =>
        {
            var (customer, amountCents, currency, dueDate) = request.Validated();
            var invoice = store.Add(context.Tenant(), customer, amountCents, currency, dueDate);
            return Results.Created($"/invoices/{invoice.Id}", InvoiceView.Of(invoice));
        });
    }

    /// <summary>The tenant's own invoice; another tenant's is as unknown as one that does not exist.</summary>
    public static Invoice Owned(this InvoiceStore store, string tenant, long id) =>
        store.Find(id) is { } invoice && invoice.Tenant == tenant
            ? invoice
            : throw new ClientMistakeException(404, "invoice-not-found", "Invoice not found", $"no invoice {id}");

    private static string Encode(long lastId) => Base64Url.EncodeToString(Encoding.UTF8.GetBytes($"v1:{lastId}"));

    private static long Decode(string cursor)
    {
        var text = Base64Url.IsValid(cursor) ? Encoding.UTF8.GetString(Base64Url.DecodeFromChars(cursor)) : "";
        return text.StartsWith("v1:", StringComparison.Ordinal)
            && long.TryParse(text.AsSpan(3), NumberStyles.None, CultureInfo.InvariantCulture, out var lastId)
                ? lastId
                : throw new ClientMistakeException(
                    400, "invalid-cursor", "Invalid cursor",
                    "this cursor was not issued by this API; start again without one");
    }
}
