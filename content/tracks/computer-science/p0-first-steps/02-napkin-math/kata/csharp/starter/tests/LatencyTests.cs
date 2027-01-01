using Xunit;

namespace Dojo.Tests;

public class LatencyTests
{
    [Fact]
    public void Two_hundred_queries()
    {
        Step[] plan = [new("dc_round_trip", 200), new("ram", 4_000)];
        Assert.Equal(100_400_000, Latency.CostNs(plan));
        Assert.Equal("100 ms", Latency.Human(Latency.CostNs(plan)));
        Assert.Equal("dc_round_trip", Latency.FindBottleneck(plan).Operation);
    }

    [Fact]
    public void Microseconds() => Assert.Equal("1.5 µs", Latency.Human(1500));
}
