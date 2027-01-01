using Dojo.Shop.Billing;

namespace Dojo.Shop.Orders;

/// <summary>Places orders and has them invoiced.</summary>
public sealed class OrderService(OrderRepository orders, InvoiceService invoices)
{
    public Order Place(string id, string customer, params IReadOnlyList<OrderLine> lines)
    {
        if (orders.Contains(id))
        {
            throw new ArgumentException($"duplicate order {id}");
        }

        var order = new Order(id, customer, lines);
        orders.Save(order);
        var net = lines.Sum(line => line.Quantity * line.UnitPriceCents);
        var invoice = invoices.Invoice(new InvoiceRequest(id, customer, net));
        order.MarkInvoiced(invoice.Id);
        return order;
    }
}
