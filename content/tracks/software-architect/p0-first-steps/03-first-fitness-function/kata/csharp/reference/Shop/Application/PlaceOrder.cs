using Dojo.Shop.Domain;
using Dojo.Shop.Infra;

namespace Dojo.Shop.Application;

/// <summary>The use case: price an order in euros and store it.</summary>
public sealed class PlaceOrder(OrderTable table, PriceConverter converter)
{
    /// <summary>Stores the order and returns its total in euro cents.</summary>
    public long Place(Order order)
    {
        var totalEuroCents = converter.ToEuroCents(order.TotalCents, order.Currency);
        table.Insert(new OrderRow(order.Id, order.Lines.Count, totalEuroCents));
        return totalEuroCents;
    }
}
