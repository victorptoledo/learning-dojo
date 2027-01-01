namespace Dojo.Shop.Pricing.Api;

public sealed record PriceRequest(Category Category, long UnitPriceCents, int Quantity, bool Member);
