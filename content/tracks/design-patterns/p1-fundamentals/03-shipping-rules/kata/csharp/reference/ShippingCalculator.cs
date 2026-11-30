using System.Collections.Frozen;

namespace Dojo;

/// <summary>Looks up the rule for a method and applies it. New methods arrive as data, not as branches.</summary>
public class ShippingCalculator(IReadOnlyDictionary<string, ShippingRule> rules)
{
    private readonly FrozenDictionary<string, ShippingRule> rules = rules.ToFrozenDictionary(StringComparer.Ordinal);

    public ShippingCalculator() : this(ShippingRules.BuiltIn())
    {
    }

    public long QuoteCents(string? method, Parcel parcel) =>
        method is not null && rules.TryGetValue(method, out var rule)
            ? rule(parcel)
            : throw new ArgumentException($"unknown shipping method: {method ?? "null"}");

    public IReadOnlyList<string> Methods => [.. rules.Keys.Order(StringComparer.Ordinal)];

    /// <summary>A new calculator that also knows <paramref name="method"/>; this one is unchanged.</summary>
    public ShippingCalculator With(string method, ShippingRule rule) =>
        new(new Dictionary<string, ShippingRule>(rules) { [method] = rule });

    /// <summary>The method with the lowest price for the parcel, skipping methods that refuse it.</summary>
    public string Cheapest(Parcel parcel)
    {
        var offers = Methods
            .Select(name => (Name: name, Price: PriceOrNull(rules[name], parcel)))
            .Where(offer => offer.Price is not null)
            .ToList();
        if (offers.Count == 0)
        {
            throw new ArgumentException("no method can ship this parcel");
        }
        return offers.MinBy(offer => offer.Price)!.Name;
    }

    private static long? PriceOrNull(ShippingRule rule, Parcel parcel)
    {
        try
        {
            return rule(parcel);
        }
        catch (ArgumentException)
        {
            return null;
        }
    }
}
