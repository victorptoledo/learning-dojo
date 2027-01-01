using Dojo.Shop.Pricing.Api;

namespace Dojo.Shop.Carts;

/// <summary>Totals a cart through the pricing port: it cannot tell which engine answers.</summary>
public sealed class Checkout(IPricing pricing)
{
    public long TotalCents(IEnumerable<CartLine> lines, bool member) => lines.Sum(line =>
        pricing.PriceCents(new PriceRequest(line.Category, line.UnitPriceCents, line.Quantity, member)));
}
