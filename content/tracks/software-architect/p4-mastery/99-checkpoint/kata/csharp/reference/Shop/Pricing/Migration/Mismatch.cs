using Dojo.Shop.Pricing.Api;

namespace Dojo.Shop.Pricing.Migration;

/// <summary>A shadow run where the modern price differed: Modern is the price or "error: ...".</summary>
public sealed record Mismatch(PriceRequest Request, long LegacyCents, string Modern);
