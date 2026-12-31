using Dojo.Shop.Orders;

namespace Dojo.Shop.Billing;

/// <summary>What billing needs to write an invoice.</summary>
public sealed record InvoiceRequest(string OrderId, string Customer, long NetCents)
{
    public static InvoiceRequest For(Order order) =>
        new(order.Id, order.Customer, order.Lines.Sum(line => line.Quantity * line.UnitPriceCents));
}
