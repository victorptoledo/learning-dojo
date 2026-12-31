using Dojo.Shop.Orders;

namespace Dojo.Shop.Billing;

/// <summary>Writes and keeps invoices.</summary>
public sealed class InvoiceService
{
    private readonly List<Invoice> invoices = [];

    public Invoice InvoiceFor(Order order)
    {
        var net = order.Lines.Sum(line => line.Quantity * line.UnitPriceCents);
        var vat = (net * 20 + 50) / 100;
        var invoice = new Invoice($"INV-{invoices.Count + 1}", order.Id, order.Customer, net, vat);
        invoices.Add(invoice);
        return invoice;
    }

    public Invoice? Find(string id) => invoices.Find(invoice => invoice.Id == id);

    public IReadOnlyList<Invoice> All() => [.. invoices];
}
