using Dojo.Shop.Catalog;
using Product = Dojo.Shop.Catalog.Product;

namespace Dojo.Shop.Warehouse;

public sealed class WarehouseService(ProductRepository products)
{
    public void Receive(string sku, int quantity)
    {
        ArgumentOutOfRangeException.ThrowIfLessThan(quantity, 1);
        Find(sku).StockOnHand += quantity;
    }

    public string PickLocation(string sku) => Find(sku).BinLocation;

    public int Stock(string sku) => Find(sku).StockOnHand;

    private Product Find(string sku) => products.Find(sku) ?? throw new ArgumentException($"unknown sku {sku}");
}
