using Xunit;

namespace Dojo.Tests;

public sealed class NetworksGradingTest
{
    [Theory]
    [InlineData("10.1.0.0/16", "10.1.0.0", true)]
    [InlineData("10.1.0.0/16", "10.1.255.254", true)]
    [InlineData("10.1.0.0/16", "10.2.0.1", false)]
    [InlineData("10.1.0.0/16", "9.1.0.1", false)]
    [InlineData("172.16.0.9", "172.16.0.9", true)]
    [InlineData("172.16.0.9", "172.16.0.10", false)]
    [InlineData("0.0.0.0/0", "255.255.255.255", true)]
    [InlineData("8.8.8.8/32", "8.8.8.9", false)]
    [InlineData("128.0.0.0/1", "200.1.1.1", true)]
    [InlineData("128.0.0.0/1", "127.255.255.255", false)]
    [InlineData("0.0.0.0/0", "unknown", false)]
    [InlineData("0.0.0.0/0", "::1", false)]
    [InlineData("0.0.0.0/0", "1.2.3", false)]
    public void ANetworkContainsItsAddresses(string network, string ip, bool expected) =>
        Assert.Equal(expected, Networks.Contain([Networks.Parse(network)], ip));

    [Fact]
    public void OneOfSeveralNetworksIsEnough()
    {
        System.Net.IPNetwork[] networks = [Networks.Parse("10.0.0.0/8"), Networks.Parse("192.168.1.10")];
        Assert.True(Networks.Contain(networks, "192.168.1.10"));
        Assert.False(Networks.Contain(networks, "192.168.1.11"));
        Assert.False(Networks.Contain([], "10.0.0.1"));
    }

    [Fact]
    public void HostBitsAreCleared() =>
        Assert.Equal(Networks.Parse("192.168.1.0/24"), Networks.Parse("192.168.1.77/24"));

    [Theory]
    [InlineData("10.0.0.0/33")]
    [InlineData("10.0.0/8")]
    [InlineData("256.0.0.1")]
    [InlineData("10.0.0.0/")]
    [InlineData("fe80::1")]
    [InlineData("proxy")]
    [InlineData("10.0.0.0/8/1")]
    public void InvalidNetworksAreRejected(string text) =>
        Assert.Throws<FormatException>(() => Networks.Parse(text));
}
