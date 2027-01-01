using Dojo.Shop.Pricing.Api;

namespace Dojo.Shop.Pricing.Modern;

/// <summary>The new pricing rules: the same results as the legacy engine, one small rule per category.</summary>
public sealed class ModernPricing : IPricing
{
    private const long EcoFeeCents = 150;
    private const long SmallOrderCents = 1000;
    private const long HandlingCents = 300;

    public long PriceCents(PriceRequest request)
    {
        if (request.Quantity < 1 || request.UnitPriceCents < 0)
        {
            throw new ArgumentException("bad line");
        }

        var baseCents = request.UnitPriceCents * request.Quantity;
        return request.Category switch
        {
            Category.Books => Books(baseCents, request.Quantity, request.Member),
            Category.Electronics => Electronics(baseCents, request.Quantity),
            Category.Grocery => Grocery(baseCents, request.Member),
            _ => throw new ArgumentException($"unknown category {request.Category}"),
        };
    }

    private static long Books(long baseCents, int quantity, bool member)
    {
        var price = member ? Percent(baseCents, 95) : baseCents;
        return quantity >= 10 ? Percent(price, 90) : price;
    }

    private static long Electronics(long baseCents, int quantity)
    {
        var price = quantity >= 3 ? Percent(baseCents, 97) : baseCents;
        return price + EcoFeeCents * quantity;
    }

    private static long Grocery(long baseCents, bool member)
    {
        var price = baseCents < SmallOrderCents ? baseCents + HandlingCents : baseCents;
        return member ? Percent(price, 90) : price;
    }

    /// <summary>Rounds down at every step, as the invoices always have.</summary>
    private static long Percent(long cents, int percent) => cents * percent / 100;
}
