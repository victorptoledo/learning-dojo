using Dojo.Shop.Billing;

namespace Dojo.Shop.Orders;

/// <summary>Orders' side of the port: a paid invoice marks its order paid.</summary>
public sealed class MarkOrderPaid(OrderRepository orders) : IPaymentListener
{
    public void InvoicePaid(string orderId) => orders.Get(orderId).MarkPaid();
}
