using Dojo.Shop.Warehouse.Api;

namespace Dojo.Shop.Warehouse;

/// <summary>Looks after the shelves.</summary>
public sealed class WarehouseService(StockItems items) : IStock
{
    public bool Reserve(string sku, int quantity)
    {
        if (items.Find(sku) is not { } item || quantity < 1 || item.OnHand < quantity)
        {
            return false;
        }

        items.Save(item with { OnHand = item.OnHand - quantity });
        return true;
    }

    public void Receive(string sku, int quantity)
    {
        ArgumentOutOfRangeException.ThrowIfLessThan(quantity, 1);
        var item = Find(sku);
        items.Save(item with { OnHand = item.OnHand + quantity });
    }

    public string PickLocation(string sku) => Find(sku).Bin;

    public int Stock(string sku) => Find(sku).OnHand;

    private StockItem Find(string sku) => items.Find(sku) ?? throw new ArgumentException($"unknown sku {sku}");
}
