using Dojo.Store.Catalog.Internal;
using Dojo.Store.Orders.Api;
using Dojo.Store.Shipping.Internal;

namespace Dojo.Store.Orders.Internal;

/// <summary>Places orders.</summary>
public sealed class OrderService(ProductTable products, OrderStore store, ShippingService shipping) : IOrders
{
    public OrderConfirmation Place(string orderId, IReadOnlyDictionary<string, int> quantities)
    {
        var goods = 0L;
        var weight = 0;
        foreach (var (sku, quantity) in quantities)
        {
            var product = products.Find(sku) ?? throw new ArgumentException($"unknown sku {sku}");
            if (quantity <= 0)
            {
                throw new ArgumentException($"bad quantity for {sku}");
            }

            goods += product.PriceCents * quantity;
            weight += product.WeightGrams * quantity;
        }

        store.Record(orderId, weight);
        var shipment = shipping.Ship(orderId);
        return new OrderConfirmation(orderId, goods, shipment.Carrier, shipment.CostCents);
    }
}
