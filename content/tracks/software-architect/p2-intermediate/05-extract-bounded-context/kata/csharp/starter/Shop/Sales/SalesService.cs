using Dojo.Shop.Catalog;
using Product = Dojo.Shop.Catalog.Product;

namespace Dojo.Shop.Sales;

public sealed class SalesService(ProductRepository products)
{
    public Quote Quote(string sku, int quantity) => new(sku, quantity, Find(sku).PriceCents * quantity);

    public void Reprice(string sku, long priceCents) => Find(sku).PriceCents = priceCents;

    public Order PlaceOrder(string orderId, string sku, int quantity)
    {
        ArgumentOutOfRangeException.ThrowIfLessThan(quantity, 1);
        var product = Find(sku);
        if (product.Discontinued)
        {
            throw new InvalidOperationException($"not for sale: {sku}");
        }

        if (product.StockOnHand < quantity)
        {
            throw new InvalidOperationException($"out of stock: {sku}");
        }

        product.StockOnHand -= quantity;
        return new Order(orderId, sku, quantity, product.PriceCents * quantity);
    }

    private Product Find(string sku) => products.Find(sku) ?? throw new ArgumentException($"unknown sku {sku}");
}
