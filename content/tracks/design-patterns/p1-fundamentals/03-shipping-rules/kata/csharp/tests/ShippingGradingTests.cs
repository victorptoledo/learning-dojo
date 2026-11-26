using System.Text.RegularExpressions;
using Xunit;
using static Dojo.Tests.GradingSupport;

namespace Dojo.Tests;

public class ShippingGradingTests
{
    private static readonly Parcel LightPt = new(1500, "PT");
    private static readonly Parcel HeavyEs = new(3200, "ES", true);
    private static readonly Parcel Freight = new(45_000, "DE");

    [Fact]
    public void Prices_do_not_change()
    {
        var calculator = new ShippingCalculator();
        Assert.Equal(499, calculator.QuoteCents("standard", LightPt));
        Assert.Equal(499 + 300 + 700 + 300, calculator.QuoteCents("standard", HeavyEs));
        Assert.Equal(499, calculator.QuoteCents("standard", new Parcel(2000, "PT")));
        Assert.Equal(499 + 150, calculator.QuoteCents("standard", new Parcel(2001, "PT")));
        Assert.Equal((1299 + 4 * 250) * 2 + 300, calculator.QuoteCents("express", HeavyEs));
        Assert.Equal(199, calculator.QuoteCents("pickup", LightPt));
        Assert.Equal(4500 + 45 * 80, calculator.QuoteCents("freight", Freight));
        Assert.Throws<ArgumentException>(() => calculator.QuoteCents("pickup", HeavyEs));
        Assert.Throws<ArgumentException>(() => calculator.QuoteCents("freight", LightPt));
        var unknown = Assert.Throws<ArgumentException>(() => calculator.QuoteCents(null, LightPt));
        Assert.Equal("unknown shipping method: null", unknown.Message);
    }

    [Fact]
    public void Every_built_in_rule_works_on_its_own()
    {
        Assert.Equal(499 + 700, ShippingRules.Standard(new Parcel(500, "FR")));
        Assert.Equal(1299 + 250, ShippingRules.Express(new Parcel(1000, "PT")));
        Assert.Equal(199, ShippingRules.Pickup(LightPt));
        Assert.Equal(4500 + 30 * 80, ShippingRules.Freight(new Parcel(30_000, "PT")));
        Assert.Equal(new HashSet<string> { "standard", "express", "pickup", "freight" }, ShippingRules.BuiltIn().Keys.ToHashSet());
    }

    [Fact]
    public void Structure_a_shipping_rule_is_a_delegate()
    {
        Assert.True(typeof(ShippingRule).IsSubclassOf(typeof(Delegate)), "ShippingRule should be a delegate type");
        var invoke = typeof(ShippingRule).GetMethod("Invoke")!;
        Assert.Equal(typeof(long), invoke.ReturnType);
        Assert.Equal([typeof(Parcel)], invoke.GetParameters().Select(parameter => parameter.ParameterType));
    }

    [Fact]
    public void A_new_method_is_added_without_touching_the_calculator()
    {
        ShippingRule drone = parcel => parcel.Grams <= 2000 ? 999 : long.MaxValue;
        var calculator = new ShippingCalculator(new Dictionary<string, ShippingRule> { ["drone"] = drone, ["standard"] = ShippingRules.Standard });
        Assert.Equal(999, calculator.QuoteCents("drone", LightPt));
        Assert.Equal(["drone", "standard"], calculator.Methods);
        Assert.Throws<ArgumentException>(() => calculator.QuoteCents("express", LightPt));
    }

    [Fact]
    public void The_calculator_keeps_its_own_copy_of_the_rules()
    {
        var rules = new Dictionary<string, ShippingRule> { ["standard"] = ShippingRules.Standard };
        var calculator = new ShippingCalculator(rules);
        rules["bike"] = _ => 350;
        Assert.Equal(["standard"], calculator.Methods);
    }

    [Fact]
    public void With_returns_a_new_calculator_and_leaves_the_old_one_alone()
    {
        var baseline = new ShippingCalculator();
        var more = baseline.With("bike", _ => 350);
        Assert.Equal(350, more.QuoteCents("bike", LightPt));
        Assert.Equal(["bike", "express", "freight", "pickup", "standard"], more.Methods);
        Assert.DoesNotContain("bike", baseline.Methods);
        Assert.Throws<ArgumentException>(() => baseline.QuoteCents("bike", LightPt));
    }

    [Fact]
    public void Cheapest_skips_methods_that_refuse_the_parcel()
    {
        var calculator = new ShippingCalculator();
        Assert.Equal("pickup", calculator.Cheapest(LightPt));
        Assert.Equal("standard", calculator.Cheapest(HeavyEs));
        Assert.Equal("standard", calculator.Cheapest(Freight));
        var picky = new ShippingCalculator(new Dictionary<string, ShippingRule> { ["pickup"] = ShippingRules.Pickup });
        Assert.Throws<ArgumentException>(() => picky.Cheapest(HeavyEs));
        var tie = new ShippingCalculator(new Dictionary<string, ShippingRule> { ["b"] = _ => 100, ["a"] = _ => 100 });
        Assert.Equal("a", tie.Cheapest(LightPt));
    }

    [Fact]
    public void Structure_the_calculator_has_no_branch_per_method()
    {
        var code = TypeBody(Code("ShippingCalculator.cs"), "ShippingCalculator");
        Assert.False(Regex.IsMatch(code, @"\bswitch\b"), "ShippingCalculator should look rules up, not switch on method names");
        Assert.False(
            Regex.IsMatch(code, @"[!=]=\s*(""""|\w*[mM]ethod\b)|\b\w*[mM]ethod\s*[!=]=|\.Equals\("),
            "ShippingCalculator should look rules up, not compare method names");
        var fields = InstanceFieldTypes(typeof(ShippingCalculator));
        Assert.True(
            fields.Count == 1 && typeof(IReadOnlyDictionary<string, ShippingRule>).IsAssignableFrom(fields[0]),
            "ShippingCalculator should hold only its dictionary of rules");
    }
}
