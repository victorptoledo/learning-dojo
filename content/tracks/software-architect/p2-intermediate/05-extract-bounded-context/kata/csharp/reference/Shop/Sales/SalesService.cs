using Dojo.Shop.Warehouse.Api;

namespace Dojo.Shop.Sales;

public sealed class SalesService(Products products, IStock stock)
{
    public Quote Quote(string sku, int quantity) => new(sku, quantity, Find(sku).PriceCents * quantity);

    public void Reprice(string sku, long priceCents) => products.Save(Find(sku) with { PriceCents = priceCents });

    public Order PlaceOrder(string orderId, string sku, int quantity)
    {
        ArgumentOutOfRangeException.ThrowIfLessThan(quantity, 1);
        var product = Find(sku);
        if (product.Discontinued)
        {
            throw new InvalidOperationException($"not for sale: {sku}");
        }

        if (!stock.Reserve(sku, quantity))
        {
            throw new InvalidOperationException($"out of stock: {sku}");
        }

        return new Order(orderId, sku, quantity, product.PriceCents * quantity);
    }

    private Product Find(string sku) => products.Find(sku) ?? throw new ArgumentException($"unknown sku {sku}");
}
