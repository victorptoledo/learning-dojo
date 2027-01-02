using System.Globalization;

namespace Dojo;

/// <summary>One line of a plan: an operation of the table and how many times it runs.</summary>
public readonly record struct Step(string Operation, long Count);

/// <summary>The most expensive operation of a plan and its share of the total, between 0 and 1.</summary>
public readonly record struct Bottleneck(string Operation, double Share);

/// <summary>Napkin math with the latency numbers every programmer should know. See README.md.</summary>
public static class Latency
{
    /// <summary>One round number per row of the lesson's table, in nanoseconds.</summary>
    public static readonly IReadOnlyDictionary<string, double> LatencyNs = new Dictionary<string, double>
    {
        ["cpu_cycle"] = 0.3,
        ["l1"] = 1,
        ["l2"] = 4,
        ["l3"] = 15,
        ["ram"] = 100,
        ["ssd_read_4k"] = 100_000,
        ["dc_round_trip"] = 500_000,
        ["disk_seek"] = 10_000_000,
        ["transatlantic_round_trip"] = 150_000_000,
    };

    private static readonly string[] Units = ["ns", "µs", "ms", "s"];

    /// <summary>The total cost of a plan, in nanoseconds.</summary>
    public static double CostNs(IEnumerable<Step> plan)
    {
        return plan.Sum(StepCost);
    }

    /// <summary>A duration with three significant digits in ns, µs, ms or s.</summary>
    public static string Human(double ns)
    {
        ArgumentOutOfRangeException.ThrowIfNegative(ns);
        var value = Round(ns);
        var unit = 0;
        while (value >= 1000 && unit < Units.Length - 1)
        {
            value = Round(value / 1000);
            unit++;
        }
        var text = value.ToString(value < 1000 ? "G3" : "F0", CultureInfo.InvariantCulture);
        return $"{text} {Units[unit]}";
    }

    /// <summary>The operation that costs the most, and its share of the total.</summary>
    public static Bottleneck FindBottleneck(IEnumerable<Step> plan)
    {
        // GroupBy keeps the order of the plan and MaxBy returns the first of equal groups
        var totals = plan
            .GroupBy(step => step.Operation)
            .Select(group => (Operation: group.Key, Cost: CostNs(group)))
            .ToList();
        var total = totals.Sum(entry => entry.Cost);
        if (total == 0)
        {
            throw new ArgumentException("the plan costs nothing", nameof(plan));
        }
        var worst = totals.MaxBy(entry => entry.Cost);
        return new Bottleneck(worst.Operation, worst.Cost / total);
    }

    private static double StepCost(Step step)
    {
        if (!LatencyNs.TryGetValue(step.Operation, out var ns))
        {
            throw new ArgumentException($"unknown operation: {step.Operation}", nameof(step));
        }
        ArgumentOutOfRangeException.ThrowIfNegative(step.Count);
        return step.Count * ns;
    }

    private static double Round(double value) =>
        double.Parse(value.ToString("G3", CultureInfo.InvariantCulture), CultureInfo.InvariantCulture);
}
