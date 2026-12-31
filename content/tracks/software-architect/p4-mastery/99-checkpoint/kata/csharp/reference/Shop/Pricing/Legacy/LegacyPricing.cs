using Dojo.Legacy;
using Dojo.Shop.Pricing.Api;

namespace Dojo.Shop.Pricing.Legacy;

/// <summary>The adapter that keeps the legacy engine's strings out of the rest of the shop.</summary>
public sealed class LegacyPricing(PriceEngine engine) : IPricing
{
    public long PriceCents(PriceRequest request)
    {
        var code = request.Category switch
        {
            Category.Books => "BK",
            Category.Electronics => "EL",
            Category.Grocery => "GR",
            _ => throw new ArgumentException($"unknown category {request.Category}"),
        };
        return engine.Calc(code, request.UnitPriceCents, request.Quantity, request.Member ? "M" : "G");
    }
}
