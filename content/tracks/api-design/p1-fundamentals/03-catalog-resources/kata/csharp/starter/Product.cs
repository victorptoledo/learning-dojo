namespace Dojo;

/// <summary>A product of the catalog. Prices are in cents to avoid floating point.</summary>
public sealed record Product(long Id, string Name, string Category, long PriceCents);
