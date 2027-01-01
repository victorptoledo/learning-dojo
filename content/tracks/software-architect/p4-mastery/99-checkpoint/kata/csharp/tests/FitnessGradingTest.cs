using Dojo.Fitness;
using System.Runtime.CompilerServices;
using Xunit;

namespace Dojo.Tests;

public class FitnessGradingTest
{
    private static readonly IReadOnlyDictionary<string, IReadOnlySet<string>> Shop = GradingGraph.Scan("Dojo.Shop");

    private static readonly string[] Engines = ["Dojo.Legacy.", "Dojo.Shop.Pricing.Legacy.", "Dojo.Shop.Pricing.Modern."];

    /// <summary>What the types of a namespace of the real shop use from these namespaces.</summary>
    private static IEnumerable<string> Uses(string user, params string[] forbidden)
    {
        Assert.Contains(Shop.Keys, type => type.StartsWith(user));
        return from entry in Shop
               where entry.Key.StartsWith(user)
               from target in entry.Value
               where forbidden.Any(target.StartsWith)
               select $"{entry.Key} -> {target}";
    }

    private static Dictionary<string, IReadOnlySet<string>> Graph(params (string Type, string[] Uses)[] entries) =>
        entries.ToDictionary(entry => entry.Type, IReadOnlySet<string> (entry) => entry.Uses.ToHashSet());

    [Fact]
    public void TheCheckoutKnowsOnlyThePricingPort()
    {
        Assert.Empty(Uses("Dojo.Shop.Carts.", [.. Engines, "Dojo.Shop.Pricing.Migration."]));
        Assert.NotEmpty(Uses("Dojo.Shop.Carts.Checkout", "Dojo.Shop.Pricing.Api.IPricing"));
    }

    [Fact]
    public void TheModernPricingKnowsNeitherTheLegacyNorTheStrangler() => Assert.Empty(Uses(
        "Dojo.Shop.Pricing.Modern.", "Dojo.Legacy.", "Dojo.Shop.Pricing.Legacy.", "Dojo.Shop.Pricing.Migration."));

    [Fact]
    public void TheStranglerAndThePortDoNotKnowTheEngines()
    {
        Assert.Empty(Uses("Dojo.Shop.Pricing.Migration.", Engines));
        Assert.Empty(Uses("Dojo.Shop.Pricing.Api.", Engines));
    }

    [Fact]
    public void TheLegacyRuleAllowsOnlyTheAdapterAndTheRoot()
    {
        var graph = Graph(
            ("Dojo.Shop.Reports.Monthly", ["Dojo.Legacy.PriceEngine", "Dojo.Legacy.Codes"]),
            ("Dojo.Shop.Pricing.Legacy.LegacyPricing", ["Dojo.Legacy.PriceEngine", "System.String"]),
            ("Dojo.Shop.Pricing.LegacyTools.Codes", ["Dojo.Legacy.PriceEngine"]),
            ("Dojo.Shop.App", ["Dojo.Legacy.PriceEngine"]),
            ("Dojo.Shop.Wiring", ["Dojo.Legacy.PriceEngine"]),
            ("Dojo.Shop.Apps.Loader", ["Dojo.Legacy.PriceEngine"]),
            ("Dojo.Shop.Carts.Cart", ["Dojo.LegacyReports.Monthly"]));
        string[] expected =
        [
            "legacy: Dojo.Shop.Apps.Loader -> Dojo.Legacy.PriceEngine",
            "legacy: Dojo.Shop.Pricing.LegacyTools.Codes -> Dojo.Legacy.PriceEngine",
            "legacy: Dojo.Shop.Reports.Monthly -> Dojo.Legacy.Codes",
            "legacy: Dojo.Shop.Reports.Monthly -> Dojo.Legacy.PriceEngine",
        ];
        Assert.Equal(expected, ArchitectureRules.Violations(graph));
    }

    [Fact]
    public void TheModernRuleKeepsTheNewCodeClean()
    {
        var graph = Graph(
            ("Dojo.Shop.Pricing.Modern.Rules", ["Dojo.Shop.Pricing.Migration.Mode"]),
            ("Dojo.Shop.Pricing.Modern.Books", ["Dojo.Shop.Pricing.Legacy.LegacyPricing", "Dojo.Shop.Pricing.Api.IPricing"]),
            ("Dojo.Shop.Pricing.Migration.StranglerPricing", ["Dojo.Shop.Pricing.Api.IPricing"]));
        string[] expected =
        [
            "modern: Dojo.Shop.Pricing.Modern.Books -> Dojo.Shop.Pricing.Legacy.LegacyPricing",
            "modern: Dojo.Shop.Pricing.Modern.Rules -> Dojo.Shop.Pricing.Migration.Mode",
        ];
        Assert.Equal(expected, ArchitectureRules.Violations(graph));
    }

    [Fact]
    public void TheApiRuleKeepsCallersOnThePort()
    {
        var graph = Graph(
            ("Dojo.Shop.Orders.Basket", ["Dojo.Shop.Pricing.Migration.StranglerPricing"]),
            ("Dojo.Shop.Carts.Checkout", ["Dojo.Shop.Pricing.Api.IPricing", "Dojo.Shop.Pricing.Modern.ModernPricing"]),
            ("Dojo.Shop.Pricing.Migration.StranglerPricing", ["Dojo.Shop.Pricing.Api.IPricing"]),
            ("Dojo.Shop.App", ["Dojo.Shop.Pricing.Modern.ModernPricing"]));
        string[] expected =
        [
            "api: Dojo.Shop.Carts.Checkout -> Dojo.Shop.Pricing.Modern.ModernPricing",
            "api: Dojo.Shop.Orders.Basket -> Dojo.Shop.Pricing.Migration.StranglerPricing",
        ];
        Assert.Equal(expected, ArchitectureRules.Violations(graph));
    }

    [Fact]
    public void ACleanGraphHasNoViolations() => Assert.Empty(ArchitectureRules.Violations(
        Graph(("Dojo.Shop.Carts.Checkout", ["Dojo.Shop.Pricing.Api.IPricing", "System.Object"]))));

    [Fact]
    public void TheBaselineMatchesTheShopExactly()
    {
        var baseline = File.ReadAllLines(BaselineFile()).Where(line => line.Trim() != "").ToList();
        Assert.Equal(["legacy: Dojo.Shop.Reports.SalesReport -> Dojo.Legacy.PriceEngine"], baseline);
        Assert.Equal(baseline, ArchitectureRules.Violations(Shop));
    }

    private static string BaselineFile([CallerFilePath] string thisFile = "") =>
        Path.Combine(Path.GetDirectoryName(Path.GetDirectoryName(thisFile))!, "fitness-baseline.txt");
}
