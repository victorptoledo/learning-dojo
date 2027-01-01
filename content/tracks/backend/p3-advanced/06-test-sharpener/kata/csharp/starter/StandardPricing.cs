namespace Dojo;

/// <summary>Given and correct: the rules your tests must pin down. Do not change this class.</summary>
public sealed class StandardPricing : IPricing
{
    public long Total(IReadOnlyList<Line> lines, string? coupon, Tier tier)
    {
        if (lines.Count == 0)
        {
            throw new ArgumentException("empty cart");
        }

        var subtotal = 0L;
        foreach (var line in lines)
        {
            if (line.Quantity is < 1 or > 100)
            {
                throw new ArgumentException($"quantity must be between 1 and 100: {line.Sku}");
            }

            var lineTotal = line.UnitCents * line.Quantity;
            subtotal += line.Quantity >= 10 ? lineTotal * 90 / 100 : lineTotal;
        }

        if (coupon is not null)
        {
            if (coupon != "SAVE5")
            {
                throw new ArgumentException($"unknown coupon: {coupon}");
            }

            if (subtotal >= 5_000)
            {
                subtotal -= 500;
            }
        }

        if (tier == Tier.Gold)
        {
            subtotal = subtotal * 95 / 100;
        }

        return subtotal < 3_000 ? subtotal + 499 : subtotal;
    }
}
