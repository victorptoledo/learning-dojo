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

    /// <summary>The total cost of a plan, in nanoseconds.</summary>
    public static double CostNs(IEnumerable<Step> plan)
    {
        throw new NotImplementedException("todo add up count * latency for each step");
    }

    /// <summary>A duration with three significant digits in ns, µs, ms or s.</summary>
    public static string Human(double ns)
    {
        throw new NotImplementedException("todo round, then pick the unit");
    }

    /// <summary>The operation that costs the most, and its share of the total.</summary>
    public static Bottleneck FindBottleneck(IEnumerable<Step> plan)
    {
        throw new NotImplementedException("todo find the dominant step");
    }
}
