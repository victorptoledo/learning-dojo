using Xunit;

namespace Dojo.Tests;

public sealed class ProblemsTest : IDisposable
{
    private readonly TestApi api = new(builder => BankApi.Build(builder, new Bank()));

    public void Dispose() => api.Dispose();

    [Fact]
    public async Task AnExistingAccountIs200()
    {
        var answer = await api.Send("GET", "/accounts/acc-1");
        Assert.Equal(200, answer.Status);
        Assert.Equal("Ada", (string?)answer.Json["owner"]);
    }

    [Fact]
    public async Task AnUnknownAccountIsA404Problem()
    {
        var answer = await api.Send("GET", "/accounts/acc-404");
        Assert.Equal(404, answer.Status);
        Assert.StartsWith("application/problem+json", answer.Header("Content-Type"));
    }
}
