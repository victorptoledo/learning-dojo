using System.Globalization;
using System.Text.RegularExpressions;

namespace Dojo;

/// <summary>"Friendlier" money and dates for the dashboard (merged without review).</summary>
public sealed record InvoiceView(
    long Id, string Customer, double Amount, string Currency, string Status, DateTime DueDate, string IssuedAt)
{
    private static readonly TimeSpan Lisbon = TimeSpan.FromHours(1);

    public static InvoiceView Of(Invoice invoice) => new(
        invoice.Id, invoice.Customer, invoice.AmountCents / 100.0, invoice.Currency, invoice.Status,
        invoice.DueDate.ToDateTime(TimeOnly.MinValue),
        invoice.IssuedAt.ToOffset(Lisbon).ToString("s", CultureInfo.InvariantCulture));
}

/// <summary>The body of a new invoice. A field that is not in the JSON is null.</summary>
public sealed record NewInvoice(string? Customer, double? Amount, string? Currency, DateOnly? DueDate)
{
    /// <summary>The values, or a BadHttpRequestException (400).</summary>
    public (string Customer, double Amount, string Currency, DateOnly DueDate) Validated() =>
        !string.IsNullOrWhiteSpace(Customer) && Amount > 0 && Regex.IsMatch(Currency ?? "", "^[A-Z]{3}$") && DueDate is not null
            ? (Customer, Amount.Value, Currency!, DueDate.Value)
            : throw new BadHttpRequestException("send a customer, a positive amount, a currency and a dueDate");
}

/// <summary>Invoices, after last month's "cleanup" refactoring.</summary>
public static class InvoiceEndpoints
{
    public static void MapInvoices(this WebApplication app, InvoiceStore store)
    {
        app.MapGet("/invoices", (HttpContext context) =>
            new { Data = store.OfTenant(context.Tenant()).Select(InvoiceView.Of) });

        app.MapGet("/invoices/{id:long}", (long id) =>
            store.Find(id) is { } invoice ? Results.Ok(InvoiceView.Of(invoice)) : Results.NotFound());

        app.MapPost("/invoices", (HttpContext context, NewInvoice request) =>
        {
            var (customer, amount, currency, dueDate) = request.Validated();
            var invoice = store.Add(context.Tenant(), customer, (long)(amount * 100), currency, dueDate);
            return Results.Created($"/invoices/{invoice.Id}", InvoiceView.Of(invoice));
        });
    }
}
