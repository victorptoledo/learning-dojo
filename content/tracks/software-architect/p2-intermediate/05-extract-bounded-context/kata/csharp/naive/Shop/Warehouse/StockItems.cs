namespace Dojo.Shop.Warehouse;

/// <summary>The warehouse's own store.</summary>
public sealed class StockItems
{
    private readonly Dictionary<string, StockItem> items = [];

    public void Save(StockItem item) => items[item.Sku] = item;

    public StockItem? Find(string sku) => items.GetValueOrDefault(sku);
}
