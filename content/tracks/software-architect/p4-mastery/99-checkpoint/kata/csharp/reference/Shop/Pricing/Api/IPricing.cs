namespace Dojo.Shop.Pricing.Api;

/// <summary>The port: the price of one cart line, in cents.</summary>
public interface IPricing
{
    long PriceCents(PriceRequest request);
}
