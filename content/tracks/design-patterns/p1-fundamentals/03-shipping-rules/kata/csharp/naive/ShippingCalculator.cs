namespace Dojo;

/// <summary>
/// Naive: the rules are delegates now, but the calculator still finds one by comparing names
/// in a loop, a branch per method in disguise. The structure tests must catch it.
/// </summary>
public class ShippingCalculator(IReadOnlyDictionary<string, ShippingRule> rules)
{
    private readonly Dictionary<string, ShippingRule> rules = new(rules);

    public ShippingCalculator() : this(ShippingRules.BuiltIn())
    {
    }

    public long QuoteCents(string? method, Parcel parcel)
    {
        foreach (var (name, rule) in rules)
        {
            if (name == method)
            {
                return rule(parcel);
            }
        }
        throw new ArgumentException($"unknown shipping method: {method ?? "null"}");
    }

    public IReadOnlyList<string> Methods => [.. rules.Keys.Order(StringComparer.Ordinal)];

    public ShippingCalculator With(string method, ShippingRule rule) =>
        new(new Dictionary<string, ShippingRule>(rules) { [method] = rule });

    public string Cheapest(Parcel parcel)
    {
        string? best = null;
        var bestPrice = long.MaxValue;
        foreach (var name in Methods)
        {
            try
            {
                var price = QuoteCents(name, parcel);
                if (price < bestPrice)
                {
                    (best, bestPrice) = (name, price);
                }
            }
            catch (ArgumentException)
            {
                // this method cannot ship the parcel
            }
        }
        return best ?? throw new ArgumentException("no method can ship this parcel");
    }
}
