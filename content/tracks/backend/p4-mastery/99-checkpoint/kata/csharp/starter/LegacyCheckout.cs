namespace Dojo;

/// <summary>
/// The checkout of the monolith still serves the users outside the rollout. In the real monolith, stock
/// and payments were local tables in this same transaction; here it simply confirms the order.
/// </summary>
public sealed class LegacyCheckout(Orders orders)
{
    public CheckoutResult Checkout(CheckoutRequest request)
    {
        // TODO: this writer knows only the old column.
        var orderId = orders.Add(request, request.CustomerName, customer: null, OrderStatus.Confirmed);
        return new CheckoutResult(orderId, OrderStatus.Confirmed, Reason: null, "legacy");
    }
}
