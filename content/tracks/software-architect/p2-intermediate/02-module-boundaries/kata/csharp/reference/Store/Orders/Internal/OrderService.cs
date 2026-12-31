using Dojo.Store.Catalog.Api;
using Dojo.Store.Orders.Api;
using Dojo.Store.Shipping.Api;

namespace Dojo.Store.Orders.Internal;

/// <summary>Places orders.</summary>
public sealed class OrderService(ICatalog catalog, IShipping shipping) : IOrders
{
    public OrderConfirmation Place(string orderId, IReadOnlyDictionary<string, int> quantities)
    {
        var goods = 0L;
        var weight = 0;
        foreach (var (sku, quantity) in quantities)
        {
            var product = catalog.Product(sku) ?? throw new ArgumentException($"unknown sku {sku}");
            if (quantity <= 0)
            {
                throw new ArgumentException($"bad quantity for {sku}");
            }

            goods += product.PriceCents * quantity;
            weight += product.WeightGrams * quantity;
        }

        var shipment = shipping.Ship(orderId, weight);
        return new OrderConfirmation(orderId, goods, shipment.Carrier, shipment.CostCents);
    }
}
