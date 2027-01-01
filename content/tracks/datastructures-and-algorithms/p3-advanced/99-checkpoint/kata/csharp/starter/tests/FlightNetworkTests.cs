using Xunit;

namespace Dojo.Tests;

public class FlightNetworkTests
{
    private static FlightNetwork Example()
    {
        var net = new FlightNetwork();
        net.AddRoute("LIS", "MAD", 40);
        net.AddRoute("MAD", "PAR", 60);
        net.AddRoute("LIS", "PAR", 150);
        net.AddRoute("PAR", "BER", 50);
        net.AddRoute("LIS", "LON", 70);
        net.AddRoute("LON", "BER", 120);
        net.AddAirport("OSL");
        return net;
    }

    [Fact]
    public void The_example_of_the_readme()
    {
        var net = Example();
        Assert.True(net.Connected("BER", "LIS"));
        Assert.False(net.Connected("LIS", "OSL"));
        Assert.Equal(150, net.Cheapest("LIS", "BER"));
        Assert.Equal(-1, net.Cheapest("BER", "LIS"));
        Assert.Equal(190, net.CheapestWithin("LIS", "BER", 2));
        Assert.Equal(-1, net.CheapestWithin("LIS", "BER", 1));
        Assert.Equal(["LIS", "LON"], net.Suggest("L", 5));
        Assert.Equal(-1, net.NetworkCost());
    }

    [Fact]
    public void Network_cost_once_every_airport_is_reachable()
    {
        var net = Example();
        net.AddRoute("OSL", "BER", 90);
        Assert.Equal(40 + 60 + 50 + 70 + 90, net.NetworkCost());
    }

    [Fact]
    public void Bad_input_is_refused()
    {
        var net = Example();
        Assert.ThrowsAny<ArgumentException>(() => net.AddRoute("LIS", "LIS", 10));
        Assert.ThrowsAny<ArgumentException>(() => net.AddRoute("LIS", "MAD", -1));
        Assert.ThrowsAny<ArgumentException>(() => net.AddAirport("lis"));
        Assert.ThrowsAny<ArgumentException>(() => net.Cheapest("LIS", "NYC"));
    }
}
