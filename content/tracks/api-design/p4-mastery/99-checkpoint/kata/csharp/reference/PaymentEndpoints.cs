using Microsoft.AspNetCore.Mvc;

namespace Dojo;

/// <summary>The body of a payment. A field that is not in the JSON is null.</summary>
public sealed record PaymentRequest(long? AmountCents)
{
    /// <summary>The amount, or a BadHttpRequestException (400).</summary>
    public long Validated() => AmountCents ?? throw new BadHttpRequestException("send the amountCents");
}

public sealed record Payment(string Id, long InvoiceId, long AmountCents, string Currency, string ChargeId);

/// <summary>Paying an invoice, safe to retry: one charge per invoice, whatever the network does.</summary>
public static class PaymentEndpoints
{
    public static void MapPayments(this WebApplication app, InvoiceStore store, PaymentGateway gateway)
    {
        var payments = new Payments(store, gateway);
        app.MapPost("/invoices/{invoiceId:long}/payments", async (
            HttpContext context,
            long invoiceId,
            PaymentRequest request,
            [FromHeader(Name = "Idempotency-Key")] string? key) =>
        {
            if (string.IsNullOrWhiteSpace(key))
            {
                throw new ClientMistakeException(
                    400, "idempotency-key-missing", "Idempotency key missing",
                    "payments need an Idempotency-Key header, so that a retry cannot charge twice");
            }

            var (payment, replayed) = await payments.PayAsync(context.Tenant(), key, invoiceId, request.Validated());
            if (replayed)
            {
                context.Response.Headers["Idempotent-Replayed"] = "true";
            }

            return Results.Created($"/invoices/{invoiceId}/payments/{payment.Id}", payment);
        });
    }
}

/// <summary>Remembers the successful payments by tenant and key. One payment runs at a time.</summary>
public sealed class Payments(InvoiceStore store, PaymentGateway gateway)
{
    private readonly SemaphoreSlim turn = new(1, 1);
    private readonly Dictionary<(string Tenant, string Key), Payment> byKey = [];
    private int count;

    public async Task<(Payment Payment, bool Replayed)> PayAsync(
        string tenant, string key, long invoiceId, long amountCents)
    {
        await turn.WaitAsync();
        try
        {
            if (!byKey.TryGetValue((tenant, key), out var known))
            {
                // This may throw, and then the key stays free.
                var payment = await ChargeAsync(store.Owned(tenant, invoiceId), amountCents);
                byKey[(tenant, key)] = payment;
                return (payment, false);
            }

            return (known.InvoiceId, known.AmountCents) == (invoiceId, amountCents)
                ? (known, true)
                : throw new ClientMistakeException(
                    422, "idempotency-key-reused", "Idempotency key reused",
                    "this Idempotency-Key was already used for a different payment");
        }
        finally
        {
            turn.Release();
        }
    }

    private async Task<Payment> ChargeAsync(Invoice invoice, long amountCents)
    {
        if (invoice.Status == Invoice.Paid)
        {
            throw new ClientMistakeException(
                409, "invoice-already-paid", "Invoice already paid", $"invoice {invoice.Id} is already paid");
        }

        if (amountCents != invoice.AmountCents)
        {
            throw new ClientMistakeException(
                422, "amount-mismatch", "Amount mismatch",
                $"the payment must be for the invoice's amount, {invoice.AmountCents} cents");
        }

        var chargeId = await gateway.ChargeAsync(invoice, amountCents);
        store.Save(invoice with { Status = Invoice.Paid });
        return new Payment($"pay_{++count}", invoice.Id, amountCents, invoice.Currency, chargeId);
    }
}
