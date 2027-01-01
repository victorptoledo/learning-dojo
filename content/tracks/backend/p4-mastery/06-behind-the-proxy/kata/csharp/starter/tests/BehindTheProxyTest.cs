using Xunit;

namespace Dojo.Tests;

public sealed class BehindTheProxyTest
{
    [Fact]
    public void DefaultsApplyWhenOnlyTheDatabaseIsSet()
    {
        var env = new Dictionary<string, string> { ["DATABASE_URL"] = "postgres://shop@db:5432/shop" };
        var settings = Settings.FromEnv(env);
        Assert.Equal((8080, "INFO"), (settings.Port, settings.LogLevel));
    }

    [Fact]
    public void TheClientIsTheAddressBeforeTheTrustedProxy()
    {
        var headers = new Dictionary<string, string>
        {
            ["Host"] = "internal:8080",
            ["X-Forwarded-For"] = "203.0.113.7",
            ["X-Forwarded-Proto"] = "https",
            ["X-Forwarded-Host"] = "shop.example.com",
        };
        var client = Forwarding.Resolve("10.0.0.5", headers, [Networks.Parse("10.0.0.0/8")]);
        Assert.Equal(new ClientInfo("203.0.113.7", "https", "shop.example.com"), client);
    }
}
