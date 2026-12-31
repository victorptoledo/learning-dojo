using Dojo.Shop.Billing;
using Dojo.Shop.Orders;

namespace Dojo.Shop;

/// <summary>The wired shop, and the composition root that builds it.</summary>
public sealed record App(
    OrderService Orders, PaymentService Payments, OrderRepository OrderRepository, InvoiceService Invoices)
{
    public static App Create()
    {
        var orderRepository = new OrderRepository();
        var invoices = new InvoiceService();
        var payments = new PaymentService(invoices, new MarkOrderPaid(orderRepository));
        return new App(new OrderService(orderRepository, invoices), payments, orderRepository, invoices);
    }
}
