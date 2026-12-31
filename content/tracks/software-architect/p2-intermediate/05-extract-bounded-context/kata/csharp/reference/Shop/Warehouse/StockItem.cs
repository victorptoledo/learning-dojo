namespace Dojo.Shop.Warehouse;

/// <summary>A product as the warehouse sees it: something with a weight, a place and a count.</summary>
public sealed record StockItem(string Sku, int WeightGrams, string Bin, int OnHand);
