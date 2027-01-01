using Xunit;

namespace Dojo.Tests;

public sealed class StatementsTest : IDisposable
{
    private readonly Database database = new();
    private readonly TestApi api;

    public StatementsTest() => api = new TestApi(builder => Wiring.Build(builder, database, new FakeRates()));

    public void Dispose()
    {
        api.Dispose();
        database.Dispose();
    }

    private Task<Answer> Get(string path) => api.Send("GET", path, null, ("X-User", "ada"));

    [Fact]
    public async Task TheOwnerReadsTheirAccount()
    {
        var id = database.AddAccount("ada", "Main", "USD", 12345);
        var answer = await Get($"/accounts/{id}");
        Assert.Equal(200, answer.Status);
        Assert.Equal("Main", (string?)answer.Json["nickname"]);
        Assert.Equal(12345, (long?)answer.Json["balanceCents"]);
    }

    [Fact]
    public async Task SomeoneElseGetsA404()
    {
        var id = database.AddAccount("bob", "Savings", "USD", 100);
        Assert.Equal(404, (await Get($"/accounts/{id}")).Status);
    }

    [Fact]
    public async Task TheStatementIsNewestFirst()
    {
        var id = database.AddAccount("ada", "Main", "USD", 0);
        database.AddEntry(id, "2026-11-01", "Salary", 300000);
        database.AddEntry(id, "2026-11-03", "Coffee", -450);
        var entries = (await Get($"/accounts/{id}/entries")).Json.AsArray();
        Assert.Equal(["Coffee", "Salary"], entries.Select(entry => (string?)entry?["description"]));
    }
}
