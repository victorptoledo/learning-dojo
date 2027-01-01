namespace Dojo;

/// <summary>
/// The checkout of the monolith still serves the users outside the rollout. In the real monolith, stock
/// and payments were local tables in this same transaction; here it simply confirms the order.
/// </summary>
public sealed class LegacyCheckout(Orders orders)
{
    public CheckoutResult Checkout(CheckoutRequest request)
    {
        // Every writer fills both columns during the migration, or the backfill never finishes.
        var orderId = orders.Add(request, request.CustomerName, request.CustomerName, OrderStatus.Confirmed);
        return new CheckoutResult(orderId, OrderStatus.Confirmed, Reason: null, "legacy");
    }
}
