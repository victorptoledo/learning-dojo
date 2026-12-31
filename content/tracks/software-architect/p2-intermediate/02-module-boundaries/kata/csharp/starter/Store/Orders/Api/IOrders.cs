namespace Dojo.Store.Orders.Api;

public sealed record OrderConfirmation(string OrderId, long GoodsCents, string Carrier, long ShippingCents);

/// <summary>What orders publishes.</summary>
public interface IOrders
{
    /// <summary>Places an order for these quantities by sku, and ships it.</summary>
    OrderConfirmation Place(string orderId, IReadOnlyDictionary<string, int> quantities);
}
