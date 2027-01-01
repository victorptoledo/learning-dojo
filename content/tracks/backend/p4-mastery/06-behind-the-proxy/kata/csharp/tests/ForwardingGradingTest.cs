using Xunit;

namespace Dojo.Tests;

public sealed class ForwardingGradingTest
{
    private readonly System.Net.IPNetwork[] proxies = [Networks.Parse("10.0.0.0/8"), Networks.Parse("192.168.1.10")];

    private ClientInfo Resolve(string remoteAddr, params (string Name, string Value)[] headers) =>
        Forwarding.Resolve(remoteAddr, headers.Select(header => KeyValuePair.Create(header.Name, header.Value)), proxies);

    [Fact]
    public void ADirectClientCannotFakeItsAddress() =>
        Assert.Equal(
            new ClientInfo("198.51.100.4", "http", "shop.example.com"),
            Resolve(
                "198.51.100.4",
                ("Host", "shop.example.com"),
                ("X-Forwarded-For", "1.2.3.4"),
                ("X-Forwarded-Proto", "https"),
                ("X-Forwarded-Host", "evil.example")));

    /// <summary>Several proxies, a spoofed entry on the left, all trusted, and no value.</summary>
    [Theory]
    [InlineData("1.2.3.4, 203.0.113.9, 192.168.1.10, 10.4.4.4", "203.0.113.9")]
    [InlineData("10.9.9.9, 203.0.113.9", "203.0.113.9")]
    [InlineData("10.3.3.3, 192.168.1.10", "10.3.3.3")]
    [InlineData("", "10.0.0.2")]
    public void TheChainIsWalkedFromTheRight(string forwarded, string expected) =>
        Assert.Equal(expected, Resolve("10.0.0.2", ("X-Forwarded-For", forwarded)).Ip);

    [Fact]
    public void SeveralHeaderLinesAndAnyCase() =>
        Assert.Equal(
            new ClientInfo("198.51.100.1", "http", "api.shop.example.com"),
            Resolve(
                "10.0.0.2",
                ("x-forwarded-for", "198.51.100.1"),
                ("HOST", "api.shop.example.com"),
                ("X-FORWARDED-FOR", " 10.1.1.1 ,")));

    [Fact]
    public void TheSchemeAndTheHostComeFromTheNearestProxy() =>
        Assert.Equal(
            new ClientInfo("203.0.113.9", "https", "shop.example.com"),
            Resolve(
                "10.0.0.2",
                ("Host", "internal:8080"),
                ("X-Forwarded-For", "203.0.113.9"),
                ("X-Forwarded-Proto", "http, HTTPS"),
                ("X-Forwarded-Host", "old.example, shop.example.com")));

    [Fact]
    public void AnOddSchemeFallsBackToHttpAndNoHostIsNull() =>
        Assert.Equal(
            new ClientInfo("203.0.113.9", "http", null),
            Resolve("10.0.0.2", ("X-Forwarded-For", "203.0.113.9"), ("X-Forwarded-Proto", "gopher")));

    [Fact]
    public void WithoutTrustedProxiesNothingIsForwarded()
    {
        var headers = new Dictionary<string, string> { ["X-Forwarded-For"] = "203.0.113.9" };
        Assert.Equal("10.0.0.2", Forwarding.Resolve("10.0.0.2", headers, []).Ip);
    }
}
