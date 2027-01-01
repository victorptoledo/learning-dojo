using Xunit;

namespace Dojo.Tests;

public sealed class SettingsGradingTest
{
    private const string Db = "postgres://shop:s3cret@db.internal:5432/shop";

    private static Dictionary<string, string> Env(params (string Name, string Value)[] variables)
    {
        var env = new Dictionary<string, string> { ["DATABASE_URL"] = Db };
        foreach (var (name, value) in variables)
        {
            env[name] = value;
        }

        return env;
    }

    private static IReadOnlyList<string> Problems(Dictionary<string, string> env) =>
        Assert.Throws<ConfigException>(() => Settings.FromEnv(env)).Problems;

    [Fact]
    public void ReadsEverySetting()
    {
        var settings = Settings.FromEnv(Env(
            ("PORT", "9090"),
            ("LOG_LEVEL", "warn"),
            ("TRUSTED_PROXIES", " 10.0.0.0/8 , ,192.168.0.1"),
            ("SHUTDOWN_GRACE_SECONDS", "45")));
        Assert.Equal((9090, Db, "WARN"), (settings.Port, settings.DatabaseUrl, settings.LogLevel));
        Assert.Equal([Networks.Parse("10.0.0.0/8"), Networks.Parse("192.168.0.1/32")], settings.TrustedProxies);
        Assert.Equal(TimeSpan.FromSeconds(45), settings.ShutdownGrace);
    }

    [Fact]
    public void DefaultsAndBlankValues()
    {
        var settings = Settings.FromEnv(Env(("PORT", ""), ("LOG_LEVEL", "  ")));
        Assert.Equal((8080, "INFO"), (settings.Port, settings.LogLevel));
        Assert.Empty(settings.TrustedProxies);
        Assert.Equal(TimeSpan.FromSeconds(20), settings.ShutdownGrace);
    }

    [Fact]
    public void TheDatabaseUrlIsRequired()
    {
        Assert.Equal(["DATABASE_URL is required"], Problems([]));
        Assert.Equal(
            ["DATABASE_URL must be a postgres:// or postgresql:// URL"],
            Problems(Env(("DATABASE_URL", "mysql://db/shop"))));
        const string Url = "postgresql://db/shop";
        Assert.Equal(Url, Settings.FromEnv(Env(("DATABASE_URL", Url))).DatabaseUrl);
    }

    [Theory]
    [InlineData("0")]
    [InlineData("65536")]
    [InlineData("http")]
    [InlineData("80.5")]
    public void ABadPortIsAProblem(string port) =>
        Assert.Equal([$"PORT must be a number from 1 to 65535, got \"{port}\""], Problems(Env(("PORT", port))));

    [Fact]
    public void TheLimitsAreValid()
    {
        Assert.Equal(1, Settings.FromEnv(Env(("PORT", "1"))).Port);
        Assert.Equal(65535, Settings.FromEnv(Env(("PORT", "65535"))).Port);
        Assert.Equal(TimeSpan.Zero, Settings.FromEnv(Env(("SHUTDOWN_GRACE_SECONDS", "0"))).ShutdownGrace);
    }

    [Fact]
    public void EveryProblemIsReportedAtOnceInOrder()
    {
        var env = new Dictionary<string, string>
        {
            ["SHUTDOWN_GRACE_SECONDS"] = "600",
            ["TRUSTED_PROXIES"] = "10.0.0.0/8, lb, 300.1.1.1",
            ["LOG_LEVEL"] = "verbose",
            ["PORT"] = "-1",
        };
        Assert.Equal(
            [
                "PORT must be a number from 1 to 65535, got \"-1\"",
                "DATABASE_URL is required",
                "LOG_LEVEL must be one of DEBUG, INFO, WARN, ERROR, got \"verbose\"",
                "TRUSTED_PROXIES has an invalid entry \"lb\"",
                "TRUSTED_PROXIES has an invalid entry \"300.1.1.1\"",
                "SHUTDOWN_GRACE_SECONDS must be a number from 0 to 300, got \"600\"",
            ],
            Problems(env));
    }

    [Theory]
    [InlineData("s3cret")]
    [InlineData("s3@cret")]
    public void TheDescriptionHidesThePassword(string password)
    {
        var url = Db.Replace("s3cret", password);
        var text = $"{Settings.FromEnv(Env(("DATABASE_URL", url)))}";
        Assert.Contains("postgres://shop:***@db.internal:5432/shop", text);
        Assert.DoesNotContain("cret", text);
    }

    [Fact]
    public void AUrlWithoutAPasswordIsShownAsItIs()
    {
        const string Url = "postgres://shop@db:5432/shop";
        Assert.Contains(Url, Settings.FromEnv(Env(("DATABASE_URL", Url))).ToString());
    }
}
