namespace Dojo.Shop.Billing;

/// <summary>Records payments of invoices.</summary>
public sealed class PaymentService(InvoiceService invoices, IPaymentListener listener)
{
    private readonly HashSet<string> paid = [];

    public void RecordPayment(string invoiceId, long cents)
    {
        var invoice = invoices.Find(invoiceId) ?? throw new ArgumentException($"unknown invoice {invoiceId}");
        if (cents != invoice.TotalCents)
        {
            throw new ArgumentException($"amount does not match invoice {invoiceId}");
        }

        if (!paid.Add(invoiceId))
        {
            throw new InvalidOperationException($"invoice already paid: {invoiceId}");
        }

        listener.InvoicePaid(invoice.OrderId);
    }
}
