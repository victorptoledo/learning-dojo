using Xunit;

namespace Dojo.Tests;

/// <summary>A few of the rules, to start from. They fail until the API follows the README.</summary>
public sealed class ExportsTest : IDisposable
{
    private readonly Partners partners = new();
    private readonly TestApi api;

    public ExportsTest()
    {
        var ticker = new Ticker();
        api = new(builder =>
            ExportsApi.Build(builder, partners, new Exporter(), new BackgroundJobs(ticker), new WebhookSender(), ticker));
    }

    public void Dispose() => api.Dispose();

    [Fact]
    public async Task AnExportRunsInTheBackground()
    {
        var acme = partners.Register("acme-test", "exports:read", "exports:write");
        var answer = await api.Send(
            "POST", "/exports", """{"dataset": "orders", "format": "csv"}""", ("Authorization", $"Bearer {acme.ApiKey}"));
        Assert.Equal(202, answer.Status);
        Assert.NotEqual("", answer.Header("Location"));
        Assert.Equal("RUNNING", (string?)answer.Json["status"]);
    }

    [Fact]
    public async Task NoKeyIs401()
    {
        var answer = await api.Send("GET", "/exports/exp_1");
        Assert.Equal(401, answer.Status);
        Assert.NotEqual("", answer.Header("WWW-Authenticate"));
    }
}
