namespace Dojo.Shop.Billing;

/// <summary>Writes and keeps invoices.</summary>
public sealed class InvoiceService
{
    private readonly List<Invoice> invoices = [];

    public Invoice Invoice(InvoiceRequest request)
    {
        var vat = (request.NetCents * 20 + 50) / 100;
        var invoice = new Invoice(
            $"INV-{invoices.Count + 1}", request.OrderId, request.Customer, request.NetCents, vat);
        invoices.Add(invoice);
        return invoice;
    }

    public Invoice? Find(string id) => invoices.Find(invoice => invoice.Id == id);

    public IReadOnlyList<Invoice> All() => [.. invoices];
}
