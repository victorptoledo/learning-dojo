namespace Dojo.Store.Catalog.Api;

/// <summary>A product as other modules see it.</summary>
public sealed record ProductView(string Sku, string Name, long PriceCents, int WeightGrams);
