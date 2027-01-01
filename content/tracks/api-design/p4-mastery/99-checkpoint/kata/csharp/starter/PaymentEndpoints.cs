namespace Dojo;

/// <summary>The body of a payment. A field that is not in the JSON is null.</summary>
public sealed record PaymentRequest(long? AmountCents)
{
    /// <summary>The amount, or a BadHttpRequestException (400).</summary>
    public long Validated() => AmountCents ?? throw new BadHttpRequestException("send the amountCents");
}

public sealed record Payment(string Id, long InvoiceId, long AmountCents, string Currency, string ChargeId);

/// <summary>Paying an invoice. The mobile app retries this call when the network is slow.</summary>
public static class PaymentEndpoints
{
    public static void MapPayments(this WebApplication app, InvoiceStore store, PaymentGateway gateway)
    {
        var payments = 0;
        app.MapPost("/invoices/{invoiceId:long}/payments", async (long invoiceId, PaymentRequest request) =>
        {
            if (store.Find(invoiceId) is not { } invoice)
            {
                return Results.NotFound();
            }

            var amountCents = request.Validated();
            var chargeId = await gateway.ChargeAsync(invoice, amountCents);
            store.Save(invoice with { Status = Invoice.Paid });
            var id = $"pay_{Interlocked.Increment(ref payments)}";
            var payment = new Payment(id, invoiceId, amountCents, invoice.Currency, chargeId);
            return Results.Created($"/invoices/{invoiceId}/payments/{id}", payment);
        });
    }
}
