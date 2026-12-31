namespace Dojo.Shop.Sales;

/// <summary>Do not change it.</summary>
public sealed record Quote(string Sku, int Quantity, long TotalCents);

/// <summary>Do not change it.</summary>
public sealed record Order(string OrderId, string Sku, int Quantity, long TotalCents);
