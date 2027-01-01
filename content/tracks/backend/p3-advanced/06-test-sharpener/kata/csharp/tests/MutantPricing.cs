using System.Runtime.CompilerServices;

namespace Dojo.Tests;

/// <summary>The pricing rules with one bug.</summary>
internal sealed class MutantPricing(string bug) : IPricing
{
    public const string Variable = "PRICING_BUG";

    /// <summary>When the variable names a bug, this run of the tests gets the mutant.</summary>
    [ModuleInitializer]
    internal static void Install()
    {
        if (Environment.GetEnvironmentVariable(Variable) is { Length: > 0 } bug)
        {
            PricingFactory.Override(new MutantPricing(bug));
        }
    }

    public long Total(IReadOnlyList<Line> lines, string? coupon, Tier tier)
    {
        if (lines.Count == 0)
        {
            return bug == "empty-cart" ? 499 : throw new ArgumentException("empty cart");
        }

        var low = bug == "quantity-zero" ? 0 : 1;
        var high = bug == "quantity-101" ? 101 : 100;
        var bulkFrom = bug == "bulk-boundary" ? 11 : 10;
        var subtotal = 0L;
        foreach (var (sku, unitCents, quantity) in lines)
        {
            if (quantity < low || quantity > high)
            {
                throw new ArgumentException($"quantity must be between 1 and 100: {sku}");
            }

            subtotal += quantity < bulkFrom ? unitCents * quantity
                : bug == "unit-rounding" ? unitCents * 90 / 100 * quantity
                : unitCents * quantity * 90 / 100;
        }

        if (bug == "gold-before-coupon" && tier == Tier.Gold)
        {
            subtotal = subtotal * 95 / 100;
        }

        if (coupon == "SAVE5")
        {
            subtotal -= subtotal >= (bug == "coupon-boundary" ? 5_001 : 5_000) ? 500 : 0;
        }
        else if (coupon is not null && bug != "unknown-coupon")
        {
            throw new ArgumentException($"unknown coupon: {coupon}");
        }

        if (bug != "gold-before-coupon" && tier == Tier.Gold)
        {
            subtotal = ((subtotal * 95) + (bug == "gold-rounding" ? 50 : 0)) / 100;
        }

        return subtotal < (bug == "shipping-boundary" ? 3_001 : 3_000) ? subtotal + 499 : subtotal;
    }
}
