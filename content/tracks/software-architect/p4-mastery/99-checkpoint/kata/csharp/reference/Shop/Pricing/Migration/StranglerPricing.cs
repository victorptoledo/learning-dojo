using Dojo.Shop.Pricing.Api;
using System.Globalization;

namespace Dojo.Shop.Pricing.Migration;

/// <summary>
/// Routes each category to the legacy engine, to a shadow run of both, or to the modern pricing.
/// A category cuts over only after a clean shadow run.
/// </summary>
public sealed class StranglerPricing(IPricing legacy, IPricing modern) : IPricing
{
    private const int CleanComparisonsBeforeCutover = 3;

    private readonly Dictionary<Category, Mode> modes = [];
    private readonly Dictionary<Category, ShadowRun> runs = [];
    private readonly List<Mismatch> mismatches = [];

    public IReadOnlyList<Mismatch> Mismatches => [.. mismatches];

    public Mode ModeOf(Category category) => modes.GetValueOrDefault(category, Mode.Legacy);

    public void Route(Category category, Mode mode)
    {
        if (mode == Mode.Modern && !ReadyToCutOver(category))
        {
            throw new InvalidOperationException($"{category} needs a clean shadow run first");
        }

        if (mode == Mode.Shadow && ModeOf(category) != Mode.Shadow)
        {
            runs[category] = new ShadowRun();
        }

        modes[category] = mode;
    }

    public long PriceCents(PriceRequest request) => ModeOf(request.Category) switch
    {
        Mode.Shadow => Shadow(request),
        Mode.Modern => modern.PriceCents(request),
        _ => legacy.PriceCents(request),
    };

    private long Shadow(PriceRequest request)
    {
        var expected = legacy.PriceCents(request);
        var actual = ModernResult(request);
        var run = runs[request.Category];
        run.Compared++;
        if (actual != expected.ToString(CultureInfo.InvariantCulture))
        {
            run.Clean = false;
            mismatches.Add(new Mismatch(request, expected, actual));
        }

        return expected;
    }

    /// <summary>The modern answer as text: a modern failure must never fail the customer's request.</summary>
    private string ModernResult(PriceRequest request)
    {
        try
        {
            return modern.PriceCents(request).ToString(CultureInfo.InvariantCulture);
        }
        catch (Exception failure)
        {
            return $"error: {failure.Message}";
        }
    }

    private bool ReadyToCutOver(Category category) =>
        ModeOf(category) == Mode.Shadow && runs[category] is { Clean: true, Compared: >= CleanComparisonsBeforeCutover };

    private sealed class ShadowRun
    {
        public int Compared { get; set; }

        public bool Clean { get; set; } = true;
    }
}
