namespace Dojo;

public enum Tier
{
    Standard,
    Gold,
}

public sealed record Line(string Sku, long UnitCents, int Quantity);

public interface IPricing
{
    /// <summary>The amount to charge, in cents. See README.md for the rules.</summary>
    long Total(IReadOnlyList<Line> lines, string? coupon, Tier tier);
}

/// <summary>Where your tests get the IPricing they test. Written for you.</summary>
public static class PricingFactory
{
    private static IPricing pricing = new StandardPricing();

    public static IPricing Create() => pricing;

    /// <summary>The grading tests use it to run your tests against other implementations.</summary>
    public static void Override(IPricing other) => pricing = other;
}
