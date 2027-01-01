using System.Globalization;
using Xunit;

namespace Dojo.Tests;

public class LatencyGradingTests
{
    private static double Cost(params Step[] plan) => Latency.CostNs(plan);

    private static Bottleneck Worst(params Step[] plan) => Latency.FindBottleneck(plan);

    [Fact]
    public void The_cost_adds_count_times_latency()
    {
        Assert.Equal(1_000, Cost(new Step("ram", 10)), 1e-6);
        Assert.Equal(3 + 8 + 15, Cost(new("l1", 3), new("l2", 2), new("l3", 1)), 1e-6);
        Assert.Equal(3, Cost(new Step("cpu_cycle", 10)), 1e-6);
    }

    [Fact]
    public void Repeated_operations_add_up() =>
        Assert.Equal(30_000_100, Cost(new("disk_seek", 1), new("ram", 1), new("disk_seek", 2)), 1e-6);

    [Fact]
    public void Counts_are_not_limited_to_32_bits() =>
        Assert.Equal(5e11, Cost(new Step("ram", 5_000_000_000)), 1.0);

    [Fact]
    public void An_empty_plan_costs_nothing()
    {
        Assert.Equal(0, Cost());
        Assert.Equal(0, Cost(new Step("transatlantic_round_trip", 0)));
    }

    [Fact]
    public void The_cost_rejects_unknown_operations_and_negative_counts()
    {
        Assert.ThrowsAny<ArgumentException>(() => Cost(new Step("quantum_leap", 1)));
        Assert.ThrowsAny<ArgumentException>(() => Cost(new Step("ram", -1)));
    }

    [Fact]
    public void The_table_is_unchanged()
    {
        Assert.Equal(100, Latency.LatencyNs["ram"]);
        Assert.Equal(500_000, Latency.LatencyNs["dc_round_trip"]);
    }

    [Theory]
    [InlineData(0, "0 ns")]
    [InlineData(0.3, "0.3 ns")]
    [InlineData(1, "1 ns")]
    [InlineData(15, "15 ns")]
    [InlineData(999, "999 ns")]
    [InlineData(999.7, "1 µs")]
    [InlineData(1_000, "1 µs")]
    [InlineData(1_500, "1.5 µs")]
    [InlineData(123_456, "123 µs")]
    [InlineData(999_700, "1 ms")]
    [InlineData(2_000_000, "2 ms")]
    [InlineData(150_000_000, "150 ms")]
    [InlineData(1_234_567_890, "1.23 s")]
    [InlineData(61_000_000_000, "61 s")]
    [InlineData(12_345_000_000_000, "12300 s")]
    public void Human_units(double ns, string text) => Assert.Equal(text, Latency.Human(ns));

    [Fact]
    public void Human_does_not_depend_on_the_culture()
    {
        var before = CultureInfo.CurrentCulture;
        try
        {
            CultureInfo.CurrentCulture = new CultureInfo("") { NumberFormat = { NumberDecimalSeparator = "," } };
            Assert.Equal("1.5 µs", Latency.Human(1500));
        }
        finally
        {
            CultureInfo.CurrentCulture = before;
        }
    }

    [Fact]
    public void Human_rejects_negative_durations() =>
        Assert.ThrowsAny<ArgumentException>(() => Latency.Human(-1));

    [Fact]
    public void The_bottleneck_and_its_share()
    {
        var found = Worst(new("dc_round_trip", 200), new("ram", 5_000));
        Assert.Equal("dc_round_trip", found.Operation);
        Assert.Equal(100_000_000 / 100_500_000.0, found.Share, 1e-9);
    }

    [Fact]
    public void The_bottleneck_adds_repeats()
    {
        var found = Worst(new("ssd_read_4k", 3), new("dc_round_trip", 1), new("ssd_read_4k", 3));
        Assert.Equal("ssd_read_4k", found.Operation);
        Assert.Equal(600_000 / 1_100_000.0, found.Share, 1e-9);
    }

    [Fact]
    public void On_a_tie_the_first_operation_wins()
    {
        Assert.Equal(new Bottleneck("l2", 0.5), Worst(new("l2", 25), new("ram", 1)));
        Assert.Equal(new Bottleneck("ram", 0.5), Worst(new("ram", 1), new("l2", 25)));
    }

    [Fact]
    public void A_plan_that_costs_nothing_has_no_bottleneck()
    {
        Assert.ThrowsAny<ArgumentException>(() => Worst());
        Assert.ThrowsAny<ArgumentException>(() => Worst(new Step("ram", 0)));
    }

    [Fact]
    public void N_plus_one_versus_one_query()
    {
        var many = Cost(new Step("dc_round_trip", 200));
        var one = Cost(new("dc_round_trip", 1), new("ram", 200));
        Assert.Equal("100 ms", Latency.Human(many));
        Assert.Equal("520 µs", Latency.Human(one));
        Assert.True(many / one > 100);
    }
}
